import json

def read_coordinates_from_json(file_path):
    # 初始化一个空列表用于存储坐标
    coordinates = []
    try:
        # 使用with语句打开文件，确保文件在使用后会被正确关闭
        with open(file_path, mode='r', newline='') as jsonfile:
            # 使用json模块的load函数读取json文件
            data= json.load(jsonfile)
            # 遍历json文件中的每一行
            for entry in data:
                if 'x' in entry and 'y' in entry and 'z' in entry:
                    try:
                        x, y, z = entry['x'], entry['y'], entry['z']
                        coordinates.append((x, y, z))
                    except ValueError:
                        print(f"Skipping invalid entry: {entry}")
                else:
                    print(f"Skipping invalid entry: {entry}")
    except FileNotFoundError:
            print(f"File not found: {file_path}")
    except json.JSONDecodeError:
        print(f"Error decoding JSON file: {file_path}")

    return coordinates


def get_coordinates(file_path):
    return read_coordinates_from_json(file_path)

# Example usage
if __name__ == "__main__":
    file_path = "points.json"  # Replace with your CSV file path
    coords = read_coordinates_from_json(file_path)
    print("Read coordinates:", coords)