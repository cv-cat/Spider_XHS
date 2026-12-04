# -*- coding: utf-8 -*-
"""
小红书爬虫 - Excel文件合并工具
用于合并已经生成的分批Excel文件
"""

import os
import pandas as pd
import glob
from loguru import logger
from pathlib import Path


class ExcelMerger:
    """Excel文件合并器"""

    def __init__(self, data_dir="crawl_output"):
        """
        初始化合并器
        :param data_dir: Excel文件存储目录
        """
        self.data_dir = data_dir
        self.ensure_dir_exists()

    def ensure_dir_exists(self):
        """确保目录存在"""
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
            logger.info(f"创建目录: {self.data_dir}")

    def find_batch_files(self, user_pattern=None):
        """
        查找所有分批文件
        :param user_pattern: 用户ID模式，如果为None则查找所有
        :return: 按用户分组的文件字典
        """
        if user_pattern:
            pattern = f"{self.data_dir}/{user_pattern}_batch_*.xlsx"
        else:
            pattern = f"{self.data_dir}/*_batch_*.xlsx"

        batch_files = glob.glob(pattern)

        # 按用户分组
        user_files = {}
        for file_path in batch_files:
            filename = os.path.basename(file_path)
            # 提取用户ID (假设格式为: 用户ID_batch_数字.xlsx)
            if "_batch_" in filename:
                user_id = filename.split("_batch_")[0]
                if user_id not in user_files:
                    user_files[user_id] = []
                user_files[user_id].append(file_path)

        # 对每个用户的文件按批次号排序
        for user_id in user_files:
            user_files[user_id].sort(key=lambda x: self._extract_batch_number(x))

        return user_files

    def _extract_batch_number(self, file_path):
        """从文件路径中提取批次号"""
        filename = os.path.basename(file_path)
        try:
            # 从 "用户ID_batch_数字.xlsx" 中提取数字
            batch_part = filename.split("_batch_")[1]
            batch_num = int(batch_part.split(".")[0])
            return batch_num
        except Exception:
            return 0

    def merge_user_files(self, file_list, output_filename):
        """
        合并指定用户的所有分批文件
        :param file_list: 文件路径列表
        :param output_filename: 输出文件名
        :return: 合并成功的记录数
        """
        all_data = []
        total_records = 0

        logger.info(f"开始合并 {len(file_list)} 个文件...")

        for i, file_path in enumerate(file_list, 1):
            try:
                df = pd.read_excel(file_path)
                records_count = len(df)
                all_data.append(df)
                total_records += records_count

                logger.info(f"  文件 {i}/{len(file_list)}: {os.path.basename(file_path)} ({records_count} 条记录)")

            except Exception as e:
                logger.error(f"  读取文件失败: {file_path}, 错误: {e}")
                continue

        if not all_data:
            logger.error("没有有效的数据可以合并！")
            return 0

        # 合并所有数据
        merged_df = pd.concat(all_data, ignore_index=True)

        # 去重处理（基于笔记ID）
        if '笔记id' in merged_df.columns:
            before_dedup = len(merged_df)
            merged_df = merged_df.drop_duplicates(subset=['笔记id'], keep='first')
            after_dedup = len(merged_df)

            if before_dedup != after_dedup:
                logger.info(f"  去重完成: {before_dedup} -> {after_dedup} 条记录")

        # 保存合并后的文件
        output_path = os.path.join(self.data_dir, output_filename)
        merged_df.to_excel(output_path, index=False)

        logger.info(f"  合并完成: {output_path} ({len(merged_df)} 条记录)")
        return len(merged_df)

    def merge_all_users(self):
        """合并所有用户的分批文件"""
        user_files = self.find_batch_files()

        if not user_files:
            logger.warning("没有找到任何分批文件！")
            logger.info("分批文件应该符合格式: 用户ID_batch_数字.xlsx")
            return

        logger.info(f"找到 {len(user_files)} 个用户的分批文件:")

        total_merged = 0
        for user_id, files in user_files.items():
            logger.info(f"\n用户: {user_id} (共 {len(files)} 个分批文件)")

            output_filename = f"{user_id}_完整数据.xlsx"
            merged_count = self.merge_user_files(files, output_filename)
            total_merged += merged_count

            if merged_count > 0:
                print(f"{user_id}: 合并完成，共 {merged_count} 条笔记")

        logger.info(f"\n全部合并完成！总共处理 {total_merged} 条记录")
        return total_merged

    def merge_specific_user(self, user_id):
        """合并指定用户的分批文件"""
        user_files = self.find_batch_files(user_id)

        if not user_files or user_id not in user_files:
            logger.warning(f"没有找到用户 {user_id} 的分批文件！")
            return 0

        files = user_files[user_id]
        logger.info(f"合并用户 {user_id} 的 {len(files)} 个分批文件")

        output_filename = f"{user_id}_完整数据.xlsx"
        merged_count = self.merge_user_files(files, output_filename)

        if merged_count > 0:
            print(f"合并完成！用户 {user_id} 共 {merged_count} 条笔记")
            print(f"文件保存为: {output_filename}")

        return merged_count

    def list_available_files(self):
        """列出所有可用的文件"""
        user_files = self.find_batch_files()

        if not user_files:
            print("当前目录没有找到分批文件")
            print(f"   目录: {os.path.abspath(self.data_dir)}")
            return

        print(f"在目录 {self.data_dir} 中找到以下分批文件:\n")

        for user_id, files in user_files.items():
            print(f"用户: {user_id}")
            for file_path in files:
                filename = os.path.basename(file_path)
                try:
                    df = pd.read_excel(file_path)
                    record_count = len(df)
                    print(f"   {filename} ({record_count} 条记录)")
                except Exception:
                    print(f"   {filename} (读取失败)")
            print()

    def clean_batch_files(self, user_id=None, confirm=False):
        """
        清理分批文件（合并后删除原分批文件）
        :param user_id: 指定用户ID，None表示所有用户
        :param confirm: 是否确认删除
        """
        if not confirm:
            print("此操作将删除分批文件，请确认后使用 confirm=True 参数")
            return

        user_files = self.find_batch_files(user_id)

        if not user_files:
            logger.info("没有找到需要清理的分批文件")
            return

        total_deleted = 0
        for uid, files in user_files.items():
            if user_id and uid != user_id:
                continue

            logger.info(f"清理用户 {uid} 的分批文件...")
            for file_path in files:
                try:
                    os.remove(file_path)
                    logger.info(f"  已删除: {os.path.basename(file_path)}")
                    total_deleted += 1
                except Exception as e:
                    logger.error(f"  删除失败: {file_path}, 错误: {e}")

        logger.info(f"清理完成！共删除 {total_deleted} 个分批文件")


def main():
    """主函数 - 提供交互式操作"""
    merger = ExcelMerger()

    print("=" * 50)
    print("小红书爬虫 - Excel文件合并工具")
    print("=" * 50)

    while True:
        print("\n请选择操作:")
        print("1. 查看所有分批文件")
        print("2. 合并所有用户的分批文件")
        print("3. 合并指定用户的分批文件")
        print("4. 清理分批文件（合并后删除原文件）")
        print("5. 退出")

        choice = input("\n请输入选项 (1-5): ").strip()

        if choice == "1":
            merger.list_available_files()

        elif choice == "2":
            print("\n开始合并所有用户的分批文件...")
            total = merger.merge_all_users()
            if total and total > 0:
                print(f"\n全部完成！共合并 {total} 条记录")

        elif choice == "3":
            user_id = input("请输入用户ID: ").strip()
            if user_id:
                print(f"\n开始合并用户 {user_id} 的分批文件...")
                merger.merge_specific_user(user_id)
            else:
                print("用户ID不能为空")

        elif choice == "4":
            print("\n此操作将删除分批文件，建议先确认合并成功")
            user_id = input("请输入用户ID (留空表示所有用户): ").strip()
            confirm = input("确认删除？(输入 yes 确认): ").strip().lower()

            if confirm == "yes":
                merger.clean_batch_files(user_id if user_id else None, confirm=True)
            else:
                print("操作已取消")

        elif choice == "5":
            print("再见！")
            break

        else:
            print("无效选项，请重新选择")


if __name__ == "__main__":
    main()
