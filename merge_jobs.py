import csv
import os
from datetime import datetime
from typing import List, Dict, Tuple
from pathlib import Path

def merge_csv_files(
    csv_configs: List[Dict[str, str]],
    output_csv: str = None
) -> None:
    """
    複数のCSVファイルを統合し、参照サイトの列を追加します。

    :param csv_configs: CSVファイルの設定リスト
        各辞書には以下のキーが必要:
        - 'file_path': CSVファイルのパス
        - 'site_name': サイト名（参照サイト列に表示される値）
    :param output_csv: 出力するCSVファイル名（Noneの場合は自動生成）
    """
    # CSVディレクトリのパスを設定
    csv_dir = Path("/Users/nakazawa/Desktop/Zidainnovation/python/CSV")
    csv_dir.mkdir(parents=True, exist_ok=True)
    
    # 出力ファイル名が指定されていない場合は自動生成
    if output_csv is None:
        execution_date = datetime.now().strftime("%Y-%m-%d")
        output_csv = f"merged_jobs_{execution_date}.csv"
    
    # 出力ファイルのフルパスを生成
    output_csv_path = csv_dir / output_csv

    # 統合データを格納するリスト
    merged_data = []
    
    # ヘッダー（参照サイト列を追加）
    header = ["参照サイト", "会社名", "時給", "勤務エリア", "職種"]
    
    # 各CSVファイルを処理
    for config in csv_configs:
        file_name = config['file_path']
        site_name = config['site_name']
        
        # CSVディレクトリからファイルを読み込む
        file_path = csv_dir / file_name
        
        if not os.path.exists(file_path):
            print(f"警告: ファイルが見つかりません: {file_path}")
            continue
        
        print(f"処理中: {file_path} (サイト: {site_name})")
        
        try:
            with open(file_path, 'r', encoding='utf-8-sig') as f:
                reader = csv.reader(f)
                # ヘッダー行をスキップ
                next(reader, None)
                
                # 各行に参照サイト列を追加
                row_count = 0
                for row in reader:
                    # 参照サイト列を先頭に追加
                    merged_row = [site_name] + row
                    merged_data.append(merged_row)
                    row_count += 1
                
                print(f"  → {row_count}件の求人データを読み込みました")
        
        except Exception as e:
            print(f"エラー: {file_path} の読み込みに失敗しました: {e}")
            continue
    
    # 会社名でソート（インデックス1が会社名）
    merged_data.sort(key=lambda x: x[1] if len(x) > 1 else "")
    
    # CSVに書き出し
    with open(output_csv_path, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(merged_data)
    
    print(f"\n統合完了: {output_csv_path}")
    print(f"合計 {len(merged_data)} 件の求人データを統合しました。")


def main():
    """
    メイン処理: CSVファイルの設定を定義して統合を実行します。
    
    新しいサイトを追加する場合は、csv_configsリストに新しい辞書を追加してください。
    """
    # CSVファイルの設定リスト
    # 新しいサイトを追加する場合は、ここに新しい辞書を追加します
    csv_configs = [
        {
            'file_path': 'kokoshiro_jobs_2025-11-12.csv',
            'site_name': 'kokoshiro'
        },
        {
            'file_path': 'ZeroOneintern_jobs_2025-11-12.csv',
            'site_name': 'ZeroOneintern'
        }
        # 新しいサイトを追加する場合は、以下のように辞書を追加:
        # {
        #     'file_path': '新しいサイト_jobs_2025-11-12.csv',
        #     'site_name': '新しいサイト名'
        # }
    ]
    
    # 統合を実行
    merge_csv_files(csv_configs)


if __name__ == "__main__":
    main()

