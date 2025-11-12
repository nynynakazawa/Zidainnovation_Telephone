import subprocess
import sys
import os
from datetime import datetime
from pathlib import Path

def run_script(script_path: str, script_name: str) -> bool:
    """
    指定されたPythonスクリプトを実行します。

    :param script_path: 実行するスクリプトのパス
    :param script_name: スクリプト名（表示用）
    :return: 実行が成功した場合True、失敗した場合False
    """
    print(f"\n{'='*60}")
    print(f"{script_name} を実行中...")
    print(f"{'='*60}")
    
    if not os.path.exists(script_path):
        print(f"エラー: ファイルが見つかりません: {script_path}")
        return False
    
    try:
        # Pythonスクリプトを実行
        result = subprocess.run(
            [sys.executable, script_path],
            check=True,
            capture_output=False,
            text=True
        )
        print(f"\n✓ {script_name} の実行が完了しました。")
        return True
    except subprocess.CalledProcessError as e:
        print(f"\n✗ {script_name} の実行中にエラーが発生しました: {e}")
        return False
    except Exception as e:
        print(f"\n✗ {script_name} の実行中に予期しないエラーが発生しました: {e}")
        return False


def main():
    """
    メイン処理: すべてのスクレイピングプログラムを順番に実行し、
    最後にマージプログラムを実行します。
    """
    # スクリプトのベースディレクトリ
    base_dir = Path(__file__).parent
    
    # 実行するスクレイピングプログラムのリスト（merge_jobs.py以外）
    scraping_scripts = [
        {
            'path': base_dir / 'kokoshiro.py',
            'name': 'kokoshiro.py'
        },
        {
            'path': base_dir / 'ZeroOneintern.py',
            'name': 'ZeroOneintern.py'
        }
        # 新しいスクレイピングプログラムを追加する場合は、ここに追加:
        # {
        #     'path': base_dir / '新しいサイト.py',
        #     'name': '新しいサイト.py'
        # }
    ]
    
    # マージプログラム
    merge_script = {
        'path': base_dir / 'merge_jobs.py',
        'name': 'merge_jobs.py'
    }
    
    print("="*60)
    print("全件取得プログラムを開始します")
    print("="*60)
    print(f"実行日時: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 各スクレイピングプログラムを実行
    success_count = 0
    failed_scripts = []
    
    for script in scraping_scripts:
        success = run_script(str(script['path']), script['name'])
        if success:
            success_count += 1
        else:
            failed_scripts.append(script['name'])
    
    # 結果サマリー
    print(f"\n{'='*60}")
    print("スクレイピング結果サマリー")
    print(f"{'='*60}")
    print(f"成功: {success_count}/{len(scraping_scripts)} スクリプト")
    if failed_scripts:
        print(f"失敗したスクリプト: {', '.join(failed_scripts)}")
    
    # マージプログラムを実行
    print(f"\n{'='*60}")
    print("マージプログラムを実行します")
    print(f"{'='*60}")
    
    merge_success = run_script(str(merge_script['path']), merge_script['name'])
    
    # 最終結果
    print(f"\n{'='*60}")
    print("全件取得プログラムの実行が完了しました")
    print(f"{'='*60}")
    if merge_success:
        print("✓ すべての処理が正常に完了しました。")
    else:
        print("✗ マージ処理でエラーが発生しました。")
    
    if failed_scripts:
        print(f"\n警告: 以下のスクリプトでエラーが発生しました:")
        for script_name in failed_scripts:
            print(f"  - {script_name}")


if __name__ == "__main__":
    main()

