import json
import os


class Loader:

    @staticmethod
    def load_from_json(file_path):
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                data = json.load(file)
            return data
        except FileNotFoundError:
            raise FileNotFoundError(f"Файл {file_path} не найден")
        except json.JSONDecodeError:
            raise ValueError("Ошибка декодирования JSON файла")
        except Exception as e:
            raise Exception(f"Ошибка при загрузке файла: {str(e)}")

    @staticmethod
    def save_to_json(data, file_path):
        try:
            with open(file_path, 'w', encoding='utf-8') as file:
                json.dump(data, file, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            raise Exception(f"Ошибка при сохранении файла: {str(e)}")

    @staticmethod
    def str_to_txt(content, file_path, mode='w', encoding='utf-8'):
        try:
            os.makedirs(os.path.dirname(file_path), exist_ok=True)

            with open(file_path, mode, encoding=encoding) as file:
                file.write(content)

            print(f"Текст успешно сохранен в: {file_path}")
            return True

        except PermissionError:
            raise PermissionError(f"Нет прав для записи в файл: {file_path}")
        except Exception as e:
            raise Exception(f"Ошибка при сохранении текста: {str(e)}")