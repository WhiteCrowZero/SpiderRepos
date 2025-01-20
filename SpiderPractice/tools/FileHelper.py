import os


class FileHelper:

    @staticmethod
    def create_dir(directory_path: str):
        """
        创建目录，如果目录已存在，不会抛出异常。

        :param directory_path: 目录路径
        :return: bool - 是否成功创建（True: 成功，False: 失败）
        """
        try:
            # 使用 os.makedirs，exist_ok=True 可以避免目录已存在时抛出异常
            os.makedirs(directory_path, exist_ok=True)
            print(f"目录 '{directory_path}' 已成功创建或已存在。")
            return True
        except Exception as e:
            print(f"创建目录 '{directory_path}' 时出错: {e}")
            return False

    @staticmethod
    def list_files_in_dir(directory_path: str, verbose: bool = False):
        """
        列出指定目录下的所有文件（仅文件，不包括子目录）。

        :param directory_path: 目录路径
        :param verbose: 是否打印消息，默认为 False
        :return: list - 文件列表，如果目录不存在或读取出错，则返回 None
        """
        if not os.path.exists(directory_path):
            print(f"目录 '{directory_path}' 不存在。")
            return None

        if not os.path.isdir(directory_path):
            print(f"路径 '{directory_path}' 不是一个有效的目录。")
            return None

        try:
            # 列出所有文件，排除子目录
            files = [file for file in os.listdir(directory_path) if os.path.isfile(os.path.join(directory_path, file))]
            if verbose:
                print(f"目录 '{directory_path}' 下的文件列表: {files}")
            return files
        except Exception as e:
            print(f"列出目录 '{directory_path}' 内容时出错: {e}")
            return None

    @staticmethod
    def list_dirs_in_dir(directory_path: str, verbose: bool = False):
        """
        列出指定目录下的所有子目录。

        :param directory_path: 目录路径
        :param verbose: 是否打印消息，默认为 False
        :return: list - 目录列表，如果目录不存在或读取出错，则返回 None
        """
        if not os.path.exists(directory_path):
            print(f"目录 '{directory_path}' 不存在。")
            return None

        if not os.path.isdir(directory_path):
            print(f"路径 '{directory_path}' 不是一个有效的目录。")
            return None

        try:
            # 列出所有子目录
            child_dirs = [child_dir for child_dir in os.listdir(directory_path) if
                          os.path.isdir(os.path.join(directory_path, child_dir))]
            if verbose:
                print(f"目录 '{directory_path}' 下的子目录列表: {child_dirs}")
            return child_dirs
        except Exception as e:
            print(f"列出目录 '{directory_path}' 内容时出错: {e}")
            return None

    @staticmethod
    def get_file_name_and_extension(file_path: str):
        """
        获取文件的名字和扩展名，扩展名不包括点（.）。

        :param file_path: 文件路径
        :return: 元组，第一个元素为文件名，第二个元素为文件扩展名（字符串，不带点），不存在部分则返回 None
        """
        # 检查文件路径是否存在并且是一个文件
        if not os.path.isfile(file_path):
            print(f"文件 '{file_path}' 不存在，或者不是一个有效的文件。")
            return None, None

        # 获取文件的基本名和扩展名
        file_name, ext = os.path.splitext(file_path)
        file_name = os.path.basename(file_name)  # 获取文件名（不包括路径）
        ext = ext.lstrip('.')  # 去掉扩展名前的点符号

        # 如果没有文件名，返回 None 作为文件名
        if not ext:
            print(f"文件 '{file_path}' 没有文件名。")
            return None, ext

        # 如果没有扩展名，返回 None 作为扩展名
        if not ext:
            print(f"文件 '{file_path}' 没有扩展名。")
            return file_name, None

        return file_name, ext

    @staticmethod
    def merge_paths(*paths):
        """
        合并多个路径部分为一个有效的文件路径。
        处理路径中的冗余斜杠，确保合并后的路径是正确的。

        :param paths: 一个或多个路径部分
        :return: 合并后的文件路径
        """
        # 过滤掉路径部分为空字符串的情况
        valid_paths = [path.strip(os.sep) for path in paths if path]

        if not valid_paths:
            print("没有有效的路径输入。")
            return None

        # 使用 os.path.join 合并路径
        merged_path = os.path.join(*valid_paths)

        # 返回合并后的路径
        return merged_path


if __name__ == '__main__':
    root_path = '../month1_code'
    files_ls = FileHelper.list_files_in_dir(root_path)
    FileHelper.list_dirs_in_dir(root_path)
    for file in files_ls:
        file_path = FileHelper.merge_paths(root_path, file)
        print(FileHelper.get_file_name_and_extension(file_path))
