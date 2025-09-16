import requests
from bs4 import BeautifulSoup
import datetime

def fetch_from_naver():
    """Plan A: 네이버 금융에서 데이터 조회를 시도합니다."""
    print("\n--- [Plan A] 네이버 금융 조회 시작 ---")
    url = "https://finance.naver.com/sise/sise_investor.nhn"
    print(f"DEBUG: URL '{url}' 접속 시도...")
    
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
        response = requests.get(url, headers=headers, timeout=5)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        tables = soup.select("div.box_type_l table.type_1")
        
        if len(tables) < 2:
            raise ValueError("페이지 구조 분석 실패 (테이블 2개 미만)")

        def parse_naver(rows, row_idx, col_idx):
            val_str = rows[row_idx].select("td")[col_idx].text.strip()
            return int(val_str.replace(',', ''))

        kospi_rows, kosdaq_rows = tables[0].select("tr"), tables[1].select("tr")
        
        results = {
            "kospi_foreign": parse_naver(kospi_rows, 1, 1),
            "kospi_inst":    parse_naver(kospi_rows, 2, 1),
            "kosdaq_foreign": parse_naver(kosdaq_rows, 1, 1),
            "kosdaq_inst":    parse_naver(kosdaq_rows, 2, 1)
        }
        print("DEBUG: 네이버 금융 파싱 성공.")
        return results, None

    except Exception as e:
        error_msg = f"네이버 조회 실패: {e}"
        print(f"ERROR: {error_msg}")
        return None, error_msg


def fetch_from_daum():
    """Plan B: 다음(카카오) 금융에서 데이터 조회를 시도합니다."""
    print("\n--- [Plan B] 다음(카카오) 금융 조회 시작 ---")
    url = "https://finance.daum.net/investors"
    print(f"DEBUG: URL '{url}' 접속 시도...")
    
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
        response = requests.get(url, headers=headers, timeout=5)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        # 코스피/코스닥 테이블을 클래스 이름으로 구분하여 선택
        tables = soup.select("div.box_contents table.tableB")
        
        if len(tables) < 2:
            raise ValueError("페이지 구조 분석 실패 (테이블 2개 미만)")

        def parse_daum(table, row_idx, col_idx):
            val_str = table.select("tbody > tr")[row_idx].select("td")[col_idx].text.strip()
            return int(val_str.replace(',', ''))

        kospi_table, kosdaq_table = tables[0], tables[1]
        
        results = {
            "kospi_foreign": parse_daum(kospi_table, 0, 3), # 외국인, 순매매
            "kospi_inst":    parse_daum(kospi_table, 1, 3), # 기관, 순매매
            "kosdaq_foreign": parse_daum(kosdaq_table, 0, 3), # 외국인, 순매매
            "kosdaq_inst":    parse_daum(kosdaq_table, 1, 3)  # 기관, 순매매
        }
        print("DEBUG: 다음 금융 파싱 성공.")
        return results, None

    except Exception as e:
        error_msg = f"다음 조회 실패: {e}"
        print(f"ERROR: {error_msg}")
        return None, error_msg

if __name__ == "__main__":
    print("="*60)
    print("다중 소스 수급 현황 스크레이핑 테스트를 시작합니다.")
    print("="*60)

    final_results, error = fetch_from_naver()

    if error:
        # 네이버 실패 시 다음에 재시도
        final_results, error = fetch_from_daum()

    # 최종 결과 출력
    print("\n" + "="*60)
    if error:
        print(f"\n[최종 진단] 모든 소스 조회 실패: {error}")
        print("네이버와 다음 금융 모두 접속에 실패했습니다.")
        print("이는 PC의 네트워크 방화벽, 인터넷 회선, 또는 다른 보안 프로그램의 문제일 가능성이 높습니다.")
    else:
        print("\n[최종 진단] 성공: 정상적으로 수급 데이터를 수신했습니다.")
        print("\n### 최종 수급 현황 결과 (단위: 억 원) ###")
        print(f"코스피 외국인 순매수: {final_results['kospi_foreign']:+,} 억원")
        print(f"코스피 기관 순매수:   {final_results['kospi_inst']:+,} 억원")
        print(f"코스닥 외국인 순매수: {final_results['kosdaq_foreign']:+,} 억원")
        print(f"코스닥 기관 순매수:   {final_results['kosdaq_inst']:+,} 억원")
    print("="*60)