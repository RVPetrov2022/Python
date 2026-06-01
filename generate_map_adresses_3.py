################################################################################################
# Любой файл с расширением CSV
# Создает файл Тег, адресс
################################################################################################
import pandas as pd
import json
import os
import glob

def create_final_mapping():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)

    # 1. Загрузка JSON-библиотеки
    if not os.path.exists('my_library.json'):
        print("Ошибка: Файл my_library.json не найден!")
        return
        
    with open('my_library.json', 'r', encoding='utf-8') as f:
        library = json.load(f)

    # 2. Поиск всех CSV файлов в текущей директории
    csv_files = glob.glob('*.csv')
    
    if not csv_files:
        print("CSV файлы не найдены!")
        return

    final_map = {}
    found_count = 0

    # Обрабатываем каждый найденный CSV файл
    for csv_file in csv_files:
        print(f"\nОбработка файла: {csv_file}")
        try:
            # Используем sep=None для автоопределения разделителя (запятая или точка с запятой)
            df = pd.read_csv(csv_file, sep=None, header=None, encoding='cp1251', engine='python').fillna('')
        except Exception as e:
            print(f"Не удалось прочитать {csv_file}: {e}")
            continue

        for i, row in df.iterrows():
            if len(row) < 2: continue

            address = str(row[0]).strip()
            name_stripped = str(row[1]).strip()

            # Тот самый детектор для ПВС (только для отладки)
            if address == "74":
                print(f"  [Строка 74] Проверка: '{name_stripped}'")
                if name_stripped in library:
                    print("  Результат: Найдено в JSON")
                else:
                    print("  Результат: Не найдено")

            if name_stripped in library:
                tag = library[name_stripped]
                final_map[tag] = address
                found_count += 1

    # 3. Сохранение результата
    with open('final_mapping.json', 'w', encoding='utf-8') as f:
        json.dump(final_map, f, ensure_ascii=False, indent=4)

    print(f"\nЗавершено. Всего обработано файлов: {len(csv_files)}")
    print(f"Итого записей в final_mapping.json: {found_count}")

if __name__ == "__main__":
    create_final_mapping()
    input("\nНажмите Enter, чтобы выйти...")

