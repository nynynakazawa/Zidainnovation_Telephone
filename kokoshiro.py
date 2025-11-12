import requests
from bs4 import BeautifulSoup
import csv
import time
import os
from urllib.parse import urljoin
from datetime import datetime
from pathlib import Path

def scrape_jobs(start_page: int = 1, last_page: int = None,
                base_url: str = "https://kokoshiro.jp/interns-search/%E6%9D%B1%E4%BA%AC%E9%83%BD%E5%BF%83/%E5%96%B6%E6%A5%AD,%E4%BC%81%E7%94%BB,%E4%BA%BA%E4%BA%8B%EF%BC%8F%E5%BA%83%E5%A0%B1,%E3%83%9E%E3%83%BC%E3%82%B1%E3%83%86%E3%82%A3%E3%83%B3%E3%82%B0",
                output_csv: str = "kokoshiro_jobs.csv") -> None:
    """
    指定されたページ範囲の求人データをスクレイピングしてCSVに出力します。

    :param start_page: 取得を開始するページ番号
    :param last_page: 取得を終了するページ番号（Noneの場合は最後のページまで取得）
    :param base_url: 求人一覧ページのベースURL（ページ番号を除く）
    :param output_csv: 出力するCSVファイル名
    """
    # CSVヘッダー定義
    header = ["会社名", "時給", "勤務エリア", "職種"]
    results = []

    # ページごとに処理
    page = start_page
    should_stop = False
    
    while not should_stop:
        # ページURLを構築（/1/, /2/ の形式）
        page_url = f"{base_url}/{page}/"
        print(f"アクセス中: {page_url}")

        try:
            # HTTPリクエストを送信
            response = requests.get(page_url, timeout=10)
            response.raise_for_status()
            # エンコーディングを明示的に設定（UTF-8）
            response.encoding = response.apparent_encoding or 'utf-8'
        except requests.RequestException as e:
            print(f"ページ読み込みエラー: {e}")
            break

        # BeautifulSoupでHTML解析
        soup = BeautifulSoup(response.text, "html.parser")

        # 各求人項目を取得（<section class="intern">内の<div class="carousel-item">）
        intern_section = soup.find("section", class_="intern")
        if not intern_section:
            print(f"ページ {page} に求人項目がありませんでした。取得を終了します。")
            break
        
        job_items = intern_section.find_all("div", class_="carousel-item")
        
        # 求人項目が0件の場合は終了（最後のページを超えた場合）
        if len(job_items) == 0:
            print(f"ページ {page} に求人項目がありませんでした。取得を終了します。")
            break

        for item in job_items:
            # 会社名
            company_div = item.find("div", class_="intern-company")
            company_name = company_div.get_text(strip=True) if company_div else ""

            # 時給
            wage_div = item.find("div", class_="intern-wage")
            salary = ""
            if wage_div:
                # 画像を除いたテキストを取得
                wage_text = wage_div.get_text(strip=True)
                # "時給"で始まる部分を抽出
                if "時給" in wage_text:
                    salary = wage_text.replace("\n", "").strip()

            # 勤務エリア
            location_div = item.find("div", class_="intern-location")
            area = ""
            if location_div:
                # 画像を除いたテキストを取得
                area_text = location_div.get_text(strip=True)
                area = area_text.replace("\n", "").strip()

            # 職種
            feature_div = item.find("div", class_="intern-feature")
            job_type = ""
            if feature_div:
                # 画像を除いたテキストを取得
                job_type_text = feature_div.get_text(strip=True)
                job_type = job_type_text.replace("\n", "").strip()

            # データが取得できた場合のみ追加
            if company_name:
                results.append([company_name, salary, area, job_type])

        print(f"ページ {page}: {len(job_items)}件の求人を取得しました。")

        # 指定された最後のページに達した場合は終了
        if last_page is not None and page >= last_page:
            break

        # politeなスクレイピングのため待機
        time.sleep(1)
        
        page += 1

    # 企業名（会社名）で昇順ソート（インデックス0が会社名）
    results.sort(key=lambda x: x[0])

    # CSVディレクトリのパスを設定
    csv_dir = Path("/Users/nakazawa/Desktop/Zidainnovation/python/CSV")
    csv_dir.mkdir(parents=True, exist_ok=True)
    
    # CSVファイルのフルパスを生成
    csv_path = csv_dir / output_csv
    
    # CSVに書き出し
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(results)
    print(f"CSV出力完了: {csv_path}")
    print(f"合計 {len(results)} 件の求人データを取得しました。")

# 使用例
if __name__ == "__main__":
    # 実行日の日付を取得（YYYY-MM-DD形式）
    execution_date = datetime.now().strftime("%Y-%m-%d")
    # 出力ファイル名を「サイト名_jobs_実行日の日付」形式で生成
    output_filename = f"kokoshiro_jobs_{execution_date}.csv"
    # 1ページ目から最後のページまで取得し、ソートしてCSVに出力
    scrape_jobs(start_page=1, last_page=None, output_csv=output_filename)

