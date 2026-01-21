import pandas as pd

csv_file_path="points.csv"
df= pd.read_csv(csv_file_path)

json_data=df.to_json(orient='records', force_ascii=False)

json_file_path ='points.json'
with open(json_file_path, 'w', encoding='utf-8') as f:
    f.write(json_data)
print(f"JSON 文件已保存到: {json_file_path}")