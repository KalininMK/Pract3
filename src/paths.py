"""Проверка путей входного и выходного файлов."""


def check_output_path(source, output):
    """Защитить входной файл при совпадении имён или ссылок."""
    if output.exists() and source.samefile(output):
        raise ValueError("Исходный и выходной файлы совпадают.")
