import requests
from bs4 import BeautifulSoup
import csv
import time
import os
from urllib.parse import urljoin
from datetime import datetime
from pathlib import Path

def get_last_page_number(base_url: str, query_params: str) -> int:
    """
    最初のページから最後のページ番号を取得します。

    :param base_url: 求人一覧ページのベースURL
    :param query_params: URLに追加するクエリパラメータ
    :return: 最後のページ番号（取得できない場合は1を返す）
    """
    try:
        page_url = f"{base_url}?{query_params}"
        response = requests.get(page_url, timeout=10)
        response.raise_for_status()
        response.encoding = response.apparent_encoding or 'utf-8'
        
        soup = BeautifulSoup(response.text, "html.parser")
        
        # ページネーション要素を探す（一般的なパターン）
        # "次へ"や"最後"などのリンク、またはページ番号のリストを探す
        pagination = soup.find("div", class_="pagination") or soup.find("nav", class_="pagination")
        
        if pagination:
            # ページ番号のリンクを全て取得
            page_links = pagination.find_all("a")
            max_page = 1
            for link in page_links:
                href = link.get("href", "")
                text = link.get_text(strip=True)
                # URLからpage=の値を取得
                if "page=" in href:
                    try:
                        page_num = int(href.split("page=")[1].split("&")[0])
                        max_page = max(max_page, page_num)
                    except (ValueError, IndexError):
                        pass
                # テキストが数字の場合
                if text.isdigit():
                    try:
                        page_num = int(text)
                        max_page = max(max_page, page_num)
                    except ValueError:
                        pass
            
            if max_page > 1:
                return max_page
        
        # ページネーションが見つからない場合は、求人項目がなくなるまで続ける
        return None
    except Exception as e:
        print(f"最後のページ番号取得エラー: {e}")
        return None

def scrape_jobs(start_page: int = 1, last_page: int = None,
                base_url: str = "https://01intern.com/job/list.html",
                query_params: str = "areas=999999999&areas=13&jobTypes=1&jobTypes=4&jobTypes=7&jobTypes=6",
                output_csv: str = "intern_jobs.csv") -> None:
    """
    指定されたページ範囲の求人データをスクレイピングしてCSVに出力します。

    :param start_page: 取得を開始するページ番号
    :param last_page: 取得を終了するページ番号（Noneの場合は最後のページまで取得）
    :param base_url: 求人一覧ページのベースURL
    :param query_params: URLに追加するクエリパラメータ
    :param output_csv: 出力するCSVファイル名
    """
    # CSVヘッダー定義
    header = ["会社名", "時給", "勤務エリア", "職種"]
    results = []

    # 最後のページ番号を取得
    if last_page is None:
        print("最後のページ番号を取得中...")
        last_page = get_last_page_number(base_url, query_params)
        if last_page is None:
            print("最後のページ番号が取得できませんでした。求人項目がなくなるまで続けます。")
            last_page = float('inf')  # 無限大として扱う
        else:
            print(f"最後のページ番号: {last_page}")

    # ページごとに処理
    page = start_page
    should_stop = False  # 募集停止中のバナーが見つかったかどうかのフラグ
    while page <= last_page and not should_stop:
        # ページURLを構築
        params = f"page={page}&{query_params}" if page > 1 else query_params
        page_url = f"{base_url}?{params}"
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

        # BeautifulSoupでHTML解析（エンコーディングを明示）
        soup = BeautifulSoup(response.text, "html.parser")

        # 各求人項目を取得
        job_items = soup.find_all("section", class_="i-job-item")
        for item in job_items:
            # 募集停止中のバナーをチェック
            banner = item.find("div", class_="i-job-banner")
            if banner:
                span = banner.find("span")
                if span and span.get_text(strip=True) == "募集停止中":
                    print(f"ページ {page} で「募集停止中」の求人を検出しました。取得を終了します。")
                    should_stop = True
                    break
            
            # 会社名
            company = item.find("h3", class_="i-job-suptitle")
            company_name = company.get_text(strip=True) if company else ""

            # 求人データリストを初期化
            salary = area = job_type = ""

            # 求人詳細情報（ul/i-job-list）から時給・勤務エリア・職種を取り出す
            details = item.find("ul", class_="i-job-list")
            if details:
                for li in details.find_all("li", class_="i-job-list-item"):
                    # 各liに含まれるテキストを抽出
                    text = li.get_text(strip=True)
                    if text.startswith("時給") or "円" in text:
                        salary = text.replace("\n", "")
                    elif "週" in text or "日〜" in text:
                        # 勤務日時はスキップ
                        continue
                    elif "駅" in text:
                        area = text.replace("\n", "")
                    else:
                        # 営業 / マーケティングなどの職種
                        job_type = text.replace("\n", "")

            results.append([company_name, salary, area, job_type])

        # 募集停止中のバナーが見つかった場合は終了
        if should_stop:
            break

        # 求人項目が0件の場合は終了（最後のページを超えた場合）
        if len(job_items) == 0:
            print(f"ページ {page} に求人項目がありませんでした。取得を終了します。")
            break

        print(f"ページ {page}: {len(job_items)}件の求人を取得しました。")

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

# 使用例
if __name__ == "__main__":
    # 実行日の日付を取得（YYYY-MM-DD形式）
    execution_date = datetime.now().strftime("%Y-%m-%d")
    # 出力ファイル名を「サイト名_jobs_実行日の日付」形式で生成
    output_filename = f"ZeroOneintern_jobs_{execution_date}.csv"
    # 1ページ目から最後のページまで取得し、ソートしてCSVに出力
    scrape_jobs(start_page=1, last_page=None, output_csv=output_filename)