import json
import requests
from urllib.parse import quote


YANDEX_DISK_API_URL = 'https://cloud-api.yandex.net/v1/disk/resources'
CAT_API_URL = 'https://cataas.com/cat/cute/says'


GROUP_NAME = 'PD-152' 


def get_cat_image(text):
    """
    Получает картинку кота с текстом с сайта cataas.com.
    Возвращает содержимое картинки в байтах.
    """
    encoded_text = quote(text)
    url = f'{CAT_API_URL}/{encoded_text}'

    response = requests.get(url)
    response.raise_for_status()

    return response.content


def create_yandex_folder(token, folder_name):
    """
    Создаёт папку на Яндекс.Диске.
    Если папка уже существует, ошибку игнорируем.
    """
    headers = {
        'Authorization': f'OAuth {token}'
    }

    params = {
        'path': folder_name
    }

    response = requests.put(YANDEX_DISK_API_URL, headers=headers, params=params)

    if response.status_code not in (201, 409):
        response.raise_for_status()


def get_upload_link(token, disk_path):
    """
    Получает ссылку для загрузки файла на Яндекс.Диск.
    """
    headers = {
        'Authorization': f'OAuth {token}'
    }

    params = {
        'path': disk_path,
        'overwrite': 'true'
    }

    response = requests.get(
        f'{YANDEX_DISK_API_URL}/upload',
        headers=headers,
        params=params
    )

    response.raise_for_status()

    return response.json()['href']


def upload_file_to_yandex_disk(token, disk_path, file_content):
    """
    Загружает файл на Яндекс.Диск по полученной upload-ссылке.
    """
    upload_link = get_upload_link(token, disk_path)

    response = requests.put(upload_link, data=file_content)
    response.raise_for_status()


def save_file_info(file_name, file_size):
    """
    Сохраняет информацию о файле в result.json.
    """
    file_info = [
        {
            'file_name': file_name,
            'size': file_size
        }
    ]

    with open('result.json', 'w', encoding='utf-8') as file:
        json.dump(file_info, file, ensure_ascii=False, indent=2)


def backup_cat_image(text, token):
    """
    Основная функция:
    получает картинку,
    создаёт папку,
    загружает картинку на Яндекс.Диск,
    сохраняет информацию в JSON.
    """
    file_name = f'{text}.jpg'
    disk_path = f'{GROUP_NAME}/{file_name}'

    cat_image = get_cat_image(text)

    create_yandex_folder(token, GROUP_NAME)

    upload_file_to_yandex_disk(token, disk_path, cat_image)

    save_file_info(file_name, len(cat_image))

    print('Картинка успешно загружена на Яндекс.Диск')
    print('Информация сохранена в result.json')


if __name__ == '__main__':
    text = input('Введите текст для картинки: ')
    token = input('Введите токен Яндекс.Диска: ')

    backup_cat_image(text, token)