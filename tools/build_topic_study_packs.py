# -*- coding: utf-8 -*-
"""Build per-topic study packs: theory summary + matched past-exam bodies."""
from __future__ import annotations

import csv
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAM_OCR = ROOT / "기출문제" / "ocr"
LECTURE_OCR = ROOT / "기본강의 교재" / "ocr"
TOPIC_CSV = ROOT / "notion" / "전체_토픽마스터.csv"
OUT_DIR = ROOT / "notion" / "토픽콘텐츠"
MANIFEST = OUT_DIR / "manifest.json"

SUBJECT_MAP = {
    "소프트웨어공학": "소프트웨어공학",
    "시스템구조": "시스템구조",
    "데이터베이스": "데이터베이스",
    "보안": "보안",
    "감리및사업관리": "감리및사업관리",
}

SECTION_TO_SUBJECT = {
    "감리및사업관리": "감리및사업관리",
    "소프트웨어공학": "소프트웨어공학",
    "데이터베이스": "데이터베이스",
    "시스템구조": "시스템구조",
    "정보보호": "보안",
    "보안": "보안",
}

# Fallback Q ranges when header missing (typical 25 each)
QRANGE = {
    "감리및사업관리": range(1, 26),
    "소프트웨어공학": range(26, 51),
    "데이터베이스": range(51, 76),
    "시스템구조": range(76, 101),
    "보안": range(101, 126),
}

# Existing Notion priority card page ids (no dashes)
PRIORITY_PAGES = {
    "UML/모델링": "3a1d85114ad181df86d2da1e32881683",
    "디자인패턴": "3a1d85114ad1818e8551f5f2decabde9",
    "소프트웨어테스트": "3a1d85114ad181888917d2c1f8f480f1",
    "애자일/스크럼·XP": "3a1d85114ad18115bb80e5b4986a25f6",
    "응집도·결합도": "3a1d85114ad18196aa69c64e74aacbd4",
    "소프트웨어품질/ISO·SQuaRE": "3a1d85114ad18162b1f5cbdd6152f7e3",
    "OSI·TCP/IP·프로토콜": "3a1d85114ad181309918dc747614e940",
    "라우팅·스위칭·장비": "3a1d85114ad1815abc11ddd808991dc6",
    "CPU·명령어·주소지정": "3a1d85114ad181059b01e770f8037f6c",
    "메모리·캐시·RAID": "3a1d85114ad181dbb17af3ee0d28dfac",
    "가상화·클라우드·클러스터": "3a1d85114ad1815b8ab2ed1e7351724c",
    "가용성·이중화·성능": "3a1d85114ad1816fa060fb28cafa3a7f",
    "SQL기초(DDL/DML/DCL)": "3a1d85114ad181319511d7cf8c125377",
    "SQL고급(JOIN/서브쿼리/VIEW)": "3a1d85114ad181b4a706f875ef370309",
    "함수종속·정규화": "3a1d85114ad18197a6d5d5830211888a",
    "ERD·데이터모델링": "3a1d85114ad181809155f88dadd32407",
    "트랜잭션·ACID·동시성": "3a1d85114ad181ce9b48f96ad46b9fcd",
    "인덱스·조인·튜닝": "3a1d85114ad1819fa80ddfaf84320e5b",
    "암호학(대칭/공개키/해시)": "3a1d85114ad181f1a57ef136ceba4803",
    "전자서명·PKI": "3a1d85114ad181eca529d0da593f116e",
    "SSL/TLS·IPSec·VPN": "3a1d85114ad18136b412cc8dca707ece",
    "방화벽·IDS/IPS": "3a1d85114ad18144b673c913c7fffc30",
    "웹해킹·OWASP": "3a1d85114ad181c69f73e8206ca546b6",
    "ISMS-P·정보보호관리": "3a1d85114ad1819a8f10d2fc5f7e005f",
    "감리법인/자격·처분": "3a1d85114ad181c79710d6a9890b27f7",
    "기능점수/대가": "3a1d85114ad181a88863e99f4aa2200d",
    "과업변경/심의": "3a1d85114ad181d9bbcde0872a661740",
    "WBS/범위관리": "3a1d85114ad18108bbcac531aabd5332",
    "감리시점/점검항목": "3a1d85114ad181599a9af6cf75c56585",
    "프로젝트성과/EVM": "3a1d85114ad18122b433f876ed505d71",
}

SUBJECT_HUBS = {
    "소프트웨어공학": "3a1d85114ad1814cb28bfe8320537ad4",
    "시스템구조": "3a1d85114ad1811899b1fb77151ad7b0",
    "데이터베이스": "3a1d85114ad181dcae2cd31f7e7fcd81",
    "보안": "3a1d85114ad181ef8fb9d652a6aa4483",
    "감리및사업관리": "3a1d85114ad1818d9f07db8476ff8204",
}

KEYWORDS: dict[str, list[str]] = {
    "UML/모델링": ["UML", "유스케이스", "시퀀스", "클래스 다이어그램", "활동 다이어그램", "상태 다이어그램", "모델링"],
    "디자인패턴": ["디자인 패턴", "GoF", "싱글톤", "옵저버", "팩토리", "어댑터", "전략 패턴", "커맨드 패턴"],
    "소프트웨어테스트": ["테스트", "블랙박스", "화이트박스", "단위 테스트", "통합 테스트", "회귀", "동치분할", "경계값"],
    "애자일/스크럼·XP": ["애자일", "스크럼", "XP", "스프린트", "백로그", "페어 프로그래밍", "칸반"],
    "응집도·결합도": ["응집도", "결합도", "모듈", "응집", "결합"],
    "소프트웨어품질/ISO·SQuaRE": ["소프트웨어 품질", "SQuaRE", "ISO/IEC 25010", "품질특성", "품질 특성"],
    "소프트웨어아키텍처": ["아키텍처", "아키텍쳐", "계층 구조", "MVC", "마이크로서비스", "파이프 필터"],
    "성숙도모델(CMMI/SPICE/SP)": ["CMMI", "SPICE", "성숙도", "프로세스 품질", "SP 인증"],
    "객체지향개념": ["객체지향", "캡슐화", "상속", "다형성", "추상화", "오버라이딩", "오버로딩"],
    "SDLC/개발프로세스": ["SDLC", "폭포수", "나선형", "프로토타이핑", "개발 생명주기", "생명 주기"],
    "검증·확인(V&V)": ["검증", "확인", "V&V", "Validation", "Verification"],
    "기능점수·비용산정": ["기능점수", "COCOMO", "비용산정", "FP", "공수"],
    "요구공학/분석": ["요구사항", "요구 공학", "요구분석", "이해관계자", "유스케이스"],
    "형상·버전관리": ["형상관리", "버전", "베이스라인", "CI", "구성관리"],
    "유지보수": ["유지보수", "유지관리", "적응적", "완전적", "교정"],
    "구현·리팩토링·CASE": ["리팩토링", "CASE", "프레임워크", "재공학", "프로그래밍"],
    "OSI·TCP/IP·프로토콜": ["OSI", "TCP/IP", "프로토콜", "UDP", "IP", "계층"],
    "라우팅·스위칭·장비": ["라우팅", "스위칭", "라우터", "스위치", "게이트웨이", "허브"],
    "네트워크응용(DNS/웹/메일)": ["DNS", "HTTP", "SMTP", "FTP", "메일", "WWW"],
    "CPU·명령어·주소지정": ["CPU", "명령어", "주소지정", "파이프라인", "레지스터", "인터럽트"],
    "메모리·캐시·RAID": ["캐시", "RAID", "메모리", "가상메모리", "페이지"],
    "서버·스토리지·백업": ["스토리지", "백업", "NAS", "SAN", "서버"],
    "가상화·클라우드·클러스터": ["가상화", "클라우드", "클러스터", "하이퍼바이저", "컨테이너"],
    "가용성·이중화·성능": ["가용성", "이중화", "업타임", "부하분산", "성능", "MTBF", "MTTR"],
    "웹·분산처리": ["분산", "미들웨어", "RPC", "웹서비스", "SOA"],
    "이동통신·IoT/USN": ["IoT", "USN", "이동통신", "5G", "센서"],
    "시스템표준·TA/가이드": ["기술아키텍처", "TA", "표준", "상호운용"],
    "운영체제·프로세스": ["운영체제", "프로세스", "스레드", "스케줄링", "세마포"],
    "AI·신기술(블록체인 등)": ["블록체인", "인공지능", "머신러닝", "AI"],
    "입출력·버스": ["버스", "DMA", "입출력", "I/O"],
    "벤치마크·용량산정": ["벤치마크", "용량산정", "TPC", "스펙마크"],
    "정보시스템·프로그래밍환경": ["정보시스템", "컴파일러", "인터프리터"],
    "SQL기초(DDL/DML/DCL)": ["DDL", "DML", "DCL", "CREATE", "INSERT", "UPDATE", "GRANT", "SQL"],
    "SQL고급(JOIN/서브쿼리/VIEW)": ["JOIN", "서브쿼리", "VIEW", "GROUP BY", "HAVING", "윈도우"],
    "함수종속·정규화": ["정규화", "함수종속", "1NF", "2NF", "3NF", "BCNF", "이상"],
    "ERD·데이터모델링": ["ERD", "개체", "관계", "카디널리티", "데이터 모델링", "식별자"],
    "트랜잭션·ACID·동시성": ["트랜잭션", "ACID", "동시성", "고립성", "락", "교착", "스케줄"],
    "관계대수·관계해석": ["관계대수", "관계해석", "셀렉트", "프로젝트", "조인"],
    "인덱스·조인·튜닝": ["인덱스", "B-트리", "해싱", "튜닝", "실행계획"],
    "무결성·키·제약조건": ["무결성", "기본키", "외래키", "후보키", "제약"],
    "DB기초·DBMS·스키마": ["DBMS", "스키마", "3단계", "외부스키마", "개념스키마"],
    "백업·회복·로그": ["회복", "체크포인트", "로그", "Redo", "Undo", "장애"],
    "저장구조·해싱·파일": ["해싱", "힙파일", "저장구조", "블록"],
    "PL/SQL·프로시저": ["프로시저", "트리거", "PL/SQL", "함수", "커서"],
    "DW·마이닝·정보검색": ["데이터웨어하우스", "OLAP", "마이닝", "리콜", "정밀도"],
    "NoSQL·분산DB·빅데이터": ["NoSQL", "빅데이터", "Hadoop", "Spark", "분산DB", "CAP"],
    "DB보안·접근통제": ["DB 보안", "접근통제", "뷰", "권한"],
    "파티션·반정규화": ["파티션", "반정규화", "비정규화"],
    "암호학(대칭/공개키/해시)": ["암호", "대칭키", "공개키", "해시", "AES", "RSA", "DES", "HMAC"],
    "전자서명·PKI": ["전자서명", "PKI", "인증서", "CA", "CRL"],
    "SSL/TLS·IPSec·VPN": ["SSL", "TLS", "IPSec", "VPN", "핸드셰이크"],
    "방화벽·IDS/IPS": ["방화벽", "IDS", "IPS", "DMZ", "패킷필터"],
    "웹해킹·OWASP": ["OWASP", "SQL 인젝션", "XSS", "CSRF", "웹해킹", "업로드"],
    "사이버공격·DoS·악성코드": ["DoS", "DDoS", "악성코드", "랜섬웨어", "피싱", "APT"],
    "인증(SSO/IAM/Kerberos)": ["SSO", "Kerberos", "인증", "IAM", "OAuth", "다중인증"],
    "접근통제모델": ["DAC", "MAC", "RBAC", "접근통제", "벨라파둘라"],
    "ISMS-P·정보보호관리": ["ISMS", "ISMS-P", "정보보호관리", "ISO 27001"],
    "개인정보보호·법령": ["개인정보", "개인정보보호법", "가명정보", "정보통신망법"],
    "개발보안·시큐어코딩": ["시큐어코딩", "개발보안", "시큐어", "취약점"],
    "시스템·OS보안": ["OS 보안", "시스템 보안", "권한상승", "패치"],
    "클라우드·모바일보안": ["클라우드 보안", "모바일 보안", "CASB"],
    "무선네트워크보안": ["무선", "WPA", "WEP", "Wi-Fi"],
    "위험관리·BCP/DRS": ["BCP", "DRS", "재해복구", "위험관리", "RTO", "RPO"],
    "포렌식·APT·침해대응": ["포렌식", "침해", "APT", "사고대응"],
    "감리법인/자격·처분": ["감리법인", "감리원", "등록", "행정처분", "전자정부법"],
    "기능점수/대가": ["기능점수", "대가산정", "사업기간", "SW사업 대가"],
    "과업변경/심의": ["과업변경", "과업심의", "사전협의"],
    "WBS/범위관리": ["WBS", "범위관리", "작업분류"],
    "감리시점/점검항목": ["감리시점", "점검항목", "수행가이드", "요구분석 감리"],
    "프로젝트성과/EVM": ["EVM", "EV", "PV", "AC", "SPI", "CPI"],
    "프로젝트 생애주기": ["생애주기", "프로젝트 생명"],
    "팀/조직": ["팀", "조직", "RACI", "역할"],
    "데이터품질/AI": ["데이터 품질", "학습용 데이터", "인공지능"],
    "지식재산권": ["지식재산", "저작권", "특허", "라이선스"],
    "감리대가산정": ["감리대가", "기본감리비", "보정"],
    "애자일/반복개발": ["애자일", "반복개발", "스프린트"],
    "일정단축기법": ["크래싱", "패스트트래킹", "일정단축"],
    "PMBOK/성과영역": ["PMBOK", "성과영역", "프로세스 그룹"],
    "과업이행점검": ["과업이행", "검수", "완료검사"],
    "장애대응/운영": ["장애", "운영", "장애관리"],
    "정보시스템 운영성과": ["운영성과", "성과관리"],
    "기타/미분류": ["감리기준", "감리"],
}


def compact_hangul(s: str) -> str:
    # remove spaces between Hangul syllables for OCR matching
    return re.sub(r"(?<=[가-힣])\s+(?=[가-힣])", "", s)


THEORIES: dict[str, str] = {
    "UML/모델링": """**핵심**
- UML: 시스템 구조·행동을 표준 기호로 표현하는 모델링 언어
- **구조**: 클래스/객체/컴포넌트/배치 다이어그램
- **행동**: 유스케이스/시퀀스/커뮤니케이션/상태/활동 다이어그램
- 유스케이스: 액터와 시스템의 상호작용(포함·확장·일반화)
- 시퀀스: 시간 순 메시지, 상태: 이벤트에 따른 상태전이
- 감리 관점: 요구·설계 산출물의 완전성·일관성·추적성 점검에 활용""",
    "디자인패턴": """**핵심**
- 반복되는 설계 문제에 대한 검증된 해결 템플릿(GoF 23)
- **생성**: Singleton, Factory, Abstract Factory, Builder, Prototype
- **구조**: Adapter, Facade, Proxy, Decorator, Composite, Bridge
- **행위**: Observer, Strategy, Command, Template Method, State
- 목적: 재사용·유지보수성·결합도 완화
- 함정: 패턴 이름과 의도(문제-해결)를 짝지어 기억""",
    "소프트웨어테스트": """**핵심**
- 결함 발견이 목적(품질 보증의 핵심 활동)
- **블랙박스**: 동치분할, 경계값, 원인-결과, 오류추정
- **화이트박스**: 구문/결정/조건/경로 커버리지
- 수준: 단위→통합→시스템→인수 / 회귀·스모크
- V모델: 개발 단계와 테스트 단계 대응
- 감리: 테스트 계획·케이스·결함관리·커버리지 증적""",
    "애자일/스크럼·XP": """**핵심**
- 짧은 반복, 고객 협업, 동작하는 소프트웨어 우선
- **스크럼**: Product Backlog, Sprint, Daily Scrum, 증분, SM/PO/Dev
- **XP**: 페어프로그래밍, TDD, 지속통합, 리팩토링, 작은 릴리스
- 칸반: WIP 제한, 흐름 시각화
- 기존 폭포수 대비 변경 수용·조기 피드백이 강점""",
    "응집도·결합도": """**핵심**
- **응집도↑ 좋음**: 기능적 > 순차적 > 통신적 > 절차적 > 시간적 > 논리정 > 우연적
- **결합도↓ 좋음**: 자료 < 스탬프 < 제어 < 외부 < 공통 < 내용
- 모듈화 원칙: 높은 응집, 낮은 결합, 정보은닉
- 출제: 보기 중 가장 바람직/바람직하지 않은 응집·결합 고르기""",
    "소프트웨어품질/ISO·SQuaRE": """**핵심**
- ISO/IEC 25010(SQuaRE): 제품 품질 특성
  - 기능적합성, 성능효율성, 호환성, 사용성, 신뢰성, 보안성, 유지보수성, 이식성
- 품질모델·메트릭·평가 프로세스로 구성
- 내부/외부/사용 중 품질 관점 구분
- 감리: 품질목표·측정·개선 활동의 체계성""",
    "소프트웨어아키텍처": """**핵심**
- 시스템의 구조·구성요소·관계·설계 원칙의 상위 뷰
- 스타일: 계층, 파이프-필터, 클라이언트-서버, MVC, 이벤트기반, MSA서비스
- 품질속성(성능·가용성·보안·수정용이성)이 아키텍처 결정의 근거
- 산출물: 아키텍처 뷰(논리/프로세스/개발/물리 등)""",
    "성숙도모델(CMMI/SPICE/SP)": """**핵심**
- CMMI 레벨: 초기→관리→정의→정량관리→최적화
- SPICE(ISO 15504): 프로세스 능력 평가
- 국내 SP(소프트웨어 프로세스 품질인증)과 연계 출제 가능
- 목적: 프로세스 개선·예측가능성·품질 안정""",
    "객체지향개념": """**핵심**
- 추상화·캡슐화·상속·다형성
- 클래스/객체, 메시지, 오버로딩 vs 오버라이딩
- 상속: 재사용, 다형성: 동일 인터페이스 다른 구현
- 객체지향 분석/설계와 UML 클래스 모델 연계""",
    "SDLC/개발프로세스": """**핵심**
- 폭포수: 단계 순차, 요구 고정에 적합 / 변경 취약
- 프로토타이핑: 조기 가시화, 요구 불명확 시
- 나선형: 위험분석 중심 반복
- 증분/반복: 부분 인도·피드백
- 방법론 선택 기준=요구 안정성·위험·일정""",
    "검증·확인(V&V)": """**핵심**
- Verification(검증): 올바르게 만들었는가(명세 준수)
- Validation(확인): 올바른 것을 만들었는가(사용자 요구)
- 리뷰·검사·테스트가 V&V 수단
- V모델과 단계별 검증 대응""",
    "기능점수·비용산정": """**핵심**
- FP: ILF/EIF/EI/EO/EQ 등 기능 규모 측정
- COCOMO/COCOMO II: 규모·비용드라이버로 노력·기간 산정
- 감리·사업관리와 교차 출제(대가·기간)""",
    "요구공학/분석": """**핵심**
- 도출→분석→명세→검증→관리
- 기능/비기능 요구, 추적성 매트릭스
- 이해관계자 식별, 우선순위, 변경관리
- 불완전·모호·충돌 요구가 결함의 주원인""",
    "형상·버전관리": """**핵심**
- 형상항목 식별·베이스라인·변경통제·상태회계·감사
- 버전/릴리스 관리, CI/CD와의 관계
- 감리: 변경 이력·승인·일관성""",
    "유지보수": """**핵심**
- 교정(버그)·적응(환경)·완전(개선)·예방
- 유지보수성↑ = 모듈화·문서·테스트 자산
- 레거시·재공학·리팩토링 구분""",
    "구현·리팩토링·CASE": """**핵심**
- 리팩토링: 외부 동작 유지, 내부 구조 개선
- CASE: 상위/하위 CASE, 산출물 자동 지원
- 프레임워크·라이브러리·코드표준""",
    "OSI·TCP/IP·프로토콜": """**핵심**
- OSI 7계층 vs TCP/IP 4계층 대응
- 주요 프로토콜: HTTP/FTP/SMTP(응용), TCP/UDP(전송), IP(인터넷)
- 포트·세션·흐름제어·혼잡제어 개념
- PDU: 비트-프레임-패킷-세그먼트-데이터""",
    "라우팅·스위칭·장비": """**핵심**
- 허브(물리)/스위치(데이터링크)/라우터(네트워크)
- L2 vs L3, VLAN, 라우팅(정적·동적)
- 게이트웨이·브리지·리피터 역할 구분""",
    "네트워크응용(DNS/웹/메일)": """**핵심**
- DNS 이름해석, HTTP/HTTPS, SMTP/POP/IMAP, FTP
- 클라이언트-서버, 쿠키/세션
- 응용계층 취약점과 보안 교차""",
    "CPU·명령어·주소지정": """**핵심**
- 인출-해독-실행, 파이프라인 해저드
- 주소지정: 즉시/직접/간접/레지스터/상대/인덱싱
- 인터럽트·DMA와 CPU 부담""",
    "메모리·캐시·RAID": """**핵심**
- 캐시 지역성, 매핑(직접/연관/세트연관)
- 가상메모리·페이지폴트
- RAID 0/1/5/6 특성(스트라이핑·미러·패리티)""",
    "서버·스토리지·백업": """**핵심**
- DAS/NAS/SAN, 백업 유형(전체/증분/차등)
- RTO/RPO와 백업 정책
- 스토리지 이중화""",
    "가상화·클라우드·클러스터": """**핵심**
- 하이퍼바이저 Type1/2, 컨테이너
- IaaS/PaaS/SaaS, 공용/사설/하이브리드
- 클러스터·부하분산·오토스케일""",
    "가용성·이중화·성능": """**핵심**
- 가용성=MTBF/(MTBF+MTTR)
- Active-Active / Active-Standby
- 병목·처리량·응답시간, 부하테스트""",
    "웹·분산처리": """**핵심**
- 분산투명성, RPC/메시지큐, 미들웨어
- SOA/웹서비스(SOAP/REST)
- 일관성·가용성 트레이드오프""",
    "이동통신·IoT/USN": """**핵심**
- IoT/USN 센서-네트워크-플랫폼
- 이동통신 세대·저전력 WAN 개념
- 보안·확장성 이슈""",
    "시스템표준·TA/가이드": """**핵심**
- 기술아키텍처(TA), 상호운용·표준 준수
- 공공 가이드·표준 프레임 연계
- 감리 시 표준 준수 점검""",
    "운영체제·프로세스": """**핵심**
- 프로세스/스레드, 스케줄링, 동기화(세마포·뮤텍스)
- 교착상태 필요조건 4가지
- 메모리·파일 관리 개요""",
    "AI·신기술(블록체인 등)": """**핵심**
- 블록체인: 분산원장·합의·스마트계약
- AI/ML 기본, 공공 AI 데이터 품질과 교차
- 신기술 리스크·거버넌스""",
    "입출력·버스": """**핵심**
- 버스 폭·클럭, DMA로 CPU 부담 감소
- 프로그램 I/O vs 인터럽트 I/O vs DMA
- 병목은 종종 I/O""",
    "벤치마크·용량산정": """**핵심**
- TPC, SPEC 등 벤치마크
- 용량산정: 사용자·트랜잭션·성장률
- 과다/과소 산정 리스크""",
    "정보시스템·프로그래밍환경": """**핵심**
- 정보시스템 구성(HW/SW/데이터/네트워크/사람)
- 컴파일 vs 인터프리트, 런타임
- 개발/운영 환경 분리""",
    "SQL기초(DDL/DML/DCL)": """**핵심**
- DDL: CREATE/ALTER/DROP
- DML: SELECT/INSERT/UPDATE/DELETE
- DCL: GRANT/REVOKE, TCL: COMMIT/ROLLBACK
- NULL, DISTINCT, ORDER BY 기본""",
    "SQL고급(JOIN/서브쿼리/VIEW)": """**핵심**
- JOIN 종류(INNER/LEFT/RIGHT/FULL), 셀프조인
- 서브쿼리(상관/비상관), EXISTS
- VIEW: 논리표, 보안·단순화 / 갱신 제한
- GROUP BY·HAVING·집계""",
    "함수종속·정규화": """**핵심**
- 부분/이행 함수종속 제거
- 1NF→2NF→3NF→BCNF
- 삽입·삭제·갱신 이상 해소가 목적
- 과도한 정규화 vs 성능(반정규화)""",
    "ERD·데이터모델링": """**핵심**
- 개체·속성·관계, 카디널리티·참여도
- 식별자(기본/대체), 관계해소(연결개체)
- 논리→물리 모델, 정규화와 함께""",
    "트랜잭션·ACID·동시성": """**핵심**
- ACID: 원자성·일관성·고립성·지속성
- 스케줄·직렬가능성, 락/2PL, 교착
- 고립수준(Read Uncommitted~Serializable)
- Dirty/Nonrepeatable/Phantom""",
    "관계대수·관계해석": """**핵심**
- 관계대수: σ π ⋈ ∪ ∩ − (절차적)
- 관계해석: 술어논리 기반(비절차적)
- SQL과의 대응 이해""",
    "인덱스·조인·튜닝": """**핵심**
- B-Tree/해시 인덱스, 클러스터/비클러스터
- 조인 알고리즘(Nested/SortMerge/Hash)
- 실행계획·통계정보, 선택도""",
    "무결성·키·제약조건": """**핵심**
- 개체/참조/영역/키 무결성
- PK/FK/UK/CHECK/NOT NULL
- 연쇄 갱신·삭제 옵션""",
    "DB기초·DBMS·스키마": """**핵심**
- DB vs DBMS, 3층 스키마(외부·개념·내부)
- 데이터독립성(논리/물리)
- 카탈로그·메타데이터""",
    "백업·회복·로그": """**핵심**
- Undo/Redo, 체크포인트
- 장애 유형(트랜잭션/시스템/미디어)
- WAL, 백업·복구 절차""",
    "저장구조·해싱·파일": """**핵심**
- 힙/순차/인덱스순차, 해싱 충돌해결
- 블록·버퍼, 클러스터링
- 저장공간 vs 접근성능""",
    "PL/SQL·프로시저": """**핵심**
- 저장프로시저·함수·트리거·커서
- 서버측 절차화로 성능·보안·재사용
- 트리거: 이벤트-조건-동작""",
    "DW·마이닝·정보검색": """**핵심**
- DW/OLAP(롤업·드릴다운), 스타스키마
- 마이닝: 분류·군집·연관
- 검색: Precision/Recall""",
    "NoSQL·분산DB·빅데이터": """**핵심**
- 문서/키값/컬럼/그래프 저장소
- CAP, 최종일관성
- Hadoop/Spark 개요""",
    "DB보안·접근통제": """**핵심**
- 권한·ROLE·VIEW로 컬럼/행 제한
- 암호화·감사로그
- SQL Injection과 방어""",
    "파티션·반정규화": """**핵심**
- 범위/리스트/해시 파티션
- 반정규화: 조인비용↓, 이상↑
- 성능 목적의 의도적 중복""",
    "암호학(대칭/공개키/해시)": """**핵심**
- 대칭(AES 등) 빠름, 키배포 문제
- 공개키(RSA 등) 키교환·서명에 유리
- 해시: 무결성, 일방향, 충돌저항
- 하이브리드 암호(세션키+공개키)""",
    "전자서명·PKI": """**핵심**
- 서명: 개인키로 서명, 공개키로 검증 → 인증·무결성·부인방지
- PKI: CA, 인증서, CRL/OCSP
- 인증서 폐지·신뢰체인""",
    "SSL/TLS·IPSec·VPN": """**핵심**
- TLS: 핸드셰이크·기록 proto, HTTPS
- IPSec: AH/ESP, 전송/터널 모드
- VPN으로 원격·지점 간 보호""",
    "방화벽·IDS/IPS": """**핵심**
- 방화벽: 패킷필터/상태기반/응용게이트웨이, DMZ
- IDS 탐지 vs IPS 차단
- 오탐·미탐 트레이드오프""",
    "웹해킹·OWASP": """**핵심**
- OWASP Top: Injection, XSS, 인증취약, 접근통제 등
- 입력검증·출력인코딩·파라미터바인딩
- 파일업로드·세션고정 방어""",
    "사이버공격·DoS·악성코드": """**핵심**
- DoS/DDoS, 악성코드 유형(바이러스·웜·트로이·랜섬)
- 사회공학·피싱
- 방어: 용량·필터링·패치·백업""",
    "인증(SSO/IAM/Kerberos)": """**핵심**
- 인증·인가·감사, MFA
- SSO, Kerberos 티켓, OAuth/OIDC
- IAM 수명주기""",
    "접근통제모델": """**핵심**
- DAC(임의)·MAC(강제)·RBAC(역할)
- BLP(비밀성)·Biba(무결성) 개요
- 최소권한·직무분리""",
    "ISMS-P·정보보호관리": """**핵심**
- ISMS/ISMS-P: 관리체계 인증
- PDCA, 위험평가·처리, 정책·조직·운영
- ISO 27001과 유사 구조""",
    "개인정보보호·법령": """**핵심**
- 개인정보보호법: 수집·이용·제공 원칙, 안전조치
- 가명정보 특례
- 유출통지·과징금 등 의무 (조문 암기보다 원칙·절차)""",
    "개발보안·시큐어코딩": """**핵심**
- SDL에 보안 내재화, 위협모델링
- 시큐어코딩 규칙, SAST/DAST
- 의존성·시크릿 관리""",
    "시스템·OS보안": """**핵심**
- 계정·권한·패치·하드닝
- 로그·감사, 악성코드 방어
- 권한상승 방지""",
    "클라우드·모바일보안": """**핵심**
- 공유책임모델, CASB, 설정오류
- 모바일 MDM/MAM, 앱 샌드박스
- 데이터 상주·암호화""",
    "무선네트워크보안": """**핵심**
- WEP 취약 → WPA2/3
- Evil Twin, 도청
- 분리 SSID·강한 인증""",
    "위험관리·BCP/DRS": """**핵심**
- 위험식별-분석-대응-모니터링
- BCP/DRS, RTO/RPO
- 백업·대체사이트""",
    "포렌식·APT·침해대응": """**핵심**
- 증거무결성·연쇄보관
- APT 단계적 침투
- 탐지-억제-제거-복구-교훈""",
    "감리법인/자격·처분": """**핵심** (2023+ 기준 우선)
- 감리법인 등록 요건, 감리원 자격·윤리
- 위법 시 행정처분·등록취소 등
- 전자정부법·감리기준과 연계""",
    "기능점수/대가": """**핵심** (2023+ 가이드 우선)
- SW사업 대가산정, 기능점수·투입공수
- 적정 사업기간 산정 기준
- 계약금액 조정 시 제비율 적용 시점""",
    "과업변경/심의": """**핵심**
- 과업변경 절차·심의
- 사전협의·투입공수 관리 관련 제도
- 변경 증적·영향분석""",
    "WBS/범위관리": """**핵심**
- WBS로 범위 분해, 작업패키지
- 범위クリー프 통제
- 일정·원가 산정의 기초""",
    "감리시점/점검항목": """**핵심** (수행가이드)
- 요구분석/설계/종료 등 감리시점
- 영역별 점검항목·증적
- 시정조치·확인""",
    "프로젝트성과/EVM": """**핵심**
- PV/EV/AC, SV/CV, SPI/CPI
- EAC/ETC 개념
- 성과 측정·예측""",
    "프로젝트 생애주기": """**핵심**
- 착수-계획-실행-감시통제-종료
- 단계 게이트, 산출물 기준
- 감리 시점과 매핑""",
    "팀/조직": """**핵심**
- 역할·책임(RACI), 의사소통
- 매트릭스 조직 등
- 이해관계자 관리""",
    "데이터품질/AI": """**핵심**
- 학습용 데이터 품질 가이드
- 정확성·완전성·최신성
- AI 사업 감리 시 데이터 점검""",
    "지식재산권": """**핵심**
- 저작권·특허·라이선스
- 용역 산출물 귀속
- OSS 라이선스 리스크""",
    "감리대가산정": """**핵심**
- 감리기준 별표 대가산정
- 기본감리비·보정
- 사업비·공수와의 관계""",
    "애자일/반복개발": """**핵심**
- 반복·증분과 감리 적용 방식
- 산출물·점검 시점 조정
- 사업관리와의 정합""",
    "일정단축기법": """**핵심**
- Crashing(자원↑)·Fast Tracking(병렬)
- 위험·비용 증가 트레이드오프
- 임계경로 이해""",
    "PMBOK/성과영역": """**핵심**
- 프로세스 그룹·지식영역/성과영역
- 통합관리 관점
- 감리 점검 프레임과 연결""",
    "과업이행점검": """**핵심**
- 과업대비 이행 증적
- 완료검사·인수
- 미이행 시 조치""",
    "장애대응/운영": """**핵심**
- 장애관리 절차·등급
- 운영성과·모니터링
- 사후조치·재발방지""",
    "정보시스템 운영성과": """**핵심**
- 운영성과 지표·평가
- 전자정부 성과관리 연계
- SLA·서비스수준""",
    "기타/미분류": """**핵심**
- 감리기준·수행가이드 일반
- 제안서 기술평가, 윤리 가이드 등
- 분류 애매 문항은 여기로 모으고 추후 재태깅""",
}


def load_topics() -> list[dict]:
    rows = []
    with TOPIC_CSV.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            rows.append(r)
    return rows


def year_from_name(name: str) -> int | None:
    m = re.search(r"(20\d{2})", name)
    return int(m.group(1)) if m else None


def parse_exam_file(path: Path) -> list[dict]:
    """Return list of {year, subject, qnum, text}."""
    raw = path.read_text(encoding="utf-8", errors="replace")
    year = year_from_name(path.name) or 0
    # skip huge solution dumps partially: still parse 2025 감리기출 if has questions
    if "답안" in path.name and "문제 및 답안" in path.name:
        pass

    # Normalize section headers positions
    header_re = re.compile(
        r"(?m)^(감리\s*및\s*사업관리|소프트웨어\s*공학|데이터베이스|시스템\s*구조|정보\s*보호)\s*$"
    )
    headers: list[tuple[int, str]] = []
    for m in header_re.finditer(raw):
        key = re.sub(r"\s+", "", m.group(1))
        subj = SECTION_TO_SUBJECT.get(key)
        if subj:
            headers.append((m.start(), subj))
    headers.sort()

    # Split questions by numbered starts at line beginning
    # Allow PAGE markers inside
    parts = re.split(r"(?m)(?=^\d{1,3}\.\s)", raw)
    questions = []
    for part in parts:
        m = re.match(r"^(\d{1,3})\.\s", part)
        if not m:
            continue
        qnum = int(m.group(1))
        if qnum < 1 or qnum > 200:
            continue
        text = part.strip()
        # trim next page noise length
        if len(text) > 3500:
            text = text[:3500] + "\n…(이하 생략)"
        # subject by header position
        pos = raw.find(part[:80]) if len(part) > 80 else raw.find(part)
        subject = None
        if headers and pos >= 0:
            for i, (hpos, subj) in enumerate(headers):
                npos = headers[i + 1][0] if i + 1 < len(headers) else len(raw)
                if hpos <= pos < npos:
                    subject = subj
                    break
        # Many papers omit explicit 정보보호 header — Q101–125 are 보안
        if subject == "시스템구조" and qnum >= 101:
            subject = "보안"
        if subject is None:
            for subj, rng in QRANGE.items():
                if qnum in rng:
                    subject = subj
                    break
        if subject is None:
            continue
        questions.append({"year": year, "subject": subject, "qnum": qnum, "text": text, "file": path.name})
    return questions


def score_topic(qtext: str, topic: str) -> int:
    keys = KEYWORDS.get(topic, [topic])
    t = qtext
    tc = compact_hangul(t)
    score = 0
    for k in keys:
        if k in t or compact_hangul(k) in tc:
            score += 2 if len(k) >= 3 else 1
    return score


def pick_questions(all_q: list[dict], topic: str, subject: str, limit: int = 8) -> list[dict]:
    cand = [q for q in all_q if q["subject"] == subject]
    # 감리 법규성 토픽: 2023+ 가중
    legalish = subject == "감리및사업관리" and topic not in {
        "WBS/범위관리",
        "프로젝트성과/EVM",
        "프로젝트 생애주기",
        "팀/조직",
        "애자일/반복개발",
        "일정단축기법",
        "PMBOK/성과영역",
        "장애대응/운영",
    }
    scored = []
    for q in cand:
        s = score_topic(q["text"], topic)
        if legalish and q["year"] and q["year"] < 2023:
            s = max(0, s - 3)
        if s > 0:
            scored.append((s, q["year"], q))
    scored.sort(key=lambda x: (-x[0], -x[1], x[2]["qnum"]))
    # dedupe similar starts
    out = []
    seen = set()
    for s, y, q in scored:
        key = (q["year"], q["qnum"])
        if key in seen:
            continue
        seen.add(key)
        out.append(q)
        if len(out) >= limit:
            break
    # if too few, take recent same-subject samples
    if len(out) < 3:
        recent = sorted([q for q in cand if q["year"] >= 2020], key=lambda q: (-q["year"], q["qnum"]))
        for q in recent:
            key = (q["year"], q["qnum"])
            if key in seen:
                continue
            out.append(q)
            seen.add(key)
            if len(out) >= min(5, limit):
                break
    return out


def lecture_snippets(topic: str, subject: str, max_chars: int = 900) -> str:
    """Best-effort OCR lecture snippets (spaces normalized for search)."""
    file_map = {
        "소프트웨어공학": ["2026_소프트웨어공학"],
        "시스템구조": ["2026_시스템구조"],
        "데이터베이스": ["2026_DB", "2026_SQL"],
        "보안": ["2026_보안"],
        "감리및사업관리": ["2026_감리", "2026_사업관리"],
    }
    prefixes = file_map.get(subject, [])
    keys = KEYWORDS.get(topic, [topic])
    chunks = []
    for path in LECTURE_OCR.glob("*.txt"):
        if "status" in path.name:
            continue
        if not any(path.name.startswith(p) for p in prefixes):
            continue
        raw = path.read_text(encoding="utf-8", errors="replace")
        compact = compact_hangul(raw)
        for k in keys:
            kk = compact_hangul(k)
            idx = compact.find(kk)
            if idx < 0:
                idx = raw.find(k)
                if idx < 0:
                    continue
                snippet = raw[max(0, idx - 80) : idx + 400]
            else:
                # map roughly back — use raw window by ratio
                ratio = idx / max(len(compact), 1)
                pos = int(ratio * len(raw))
                snippet = raw[max(0, pos - 80) : pos + 400]
            snippet = re.sub(r"[ \t]+", " ", snippet)
            snippet = re.sub(r"(?<=[가-힣])\s+(?=[가-힣])", "", snippet)
            chunks.append(f"(출처: {path.name})\n{snippet.strip()}")
            break
        if len(chunks) >= 2:
            break
    if not chunks:
        return "_교재 OCR에서 직접 발췌를 찾지 못함. 위 이론 요약 + searchable PDF 검색을 병행하세요._"
    text = "\n\n".join(chunks)
    return text[:max_chars]


def render_markdown(topic_row: dict, questions: list[dict], lecture: str) -> str:
    topic = topic_row["주제"]
    subject = topic_row["과목"]
    theory = THEORIES.get(topic, "_요약 준비 중_")
    lines = [
        f"> 과목: **{subject}** · 추천순서 **{topic_row.get('추천순서','')}** · 중요도 **{topic_row.get('중요도점수','')}**",
        "",
        "## 학습 체크",
        "- [ ] 이론 요약 암기",
        "- [ ] 교재 searchable PDF 해당 단원 정독",
        "- [ ] 아래 기출 풀이",
        "- [ ] 변형 1~2문항",
        "- [ ] 오답노트 정리",
        "",
        "## 이론 요약 (단권화)",
        theory,
        "",
        "## 교재 OCR 참고 발췌",
        lecture,
        "",
        "## 기출 본문 (토픽 매칭)",
        "_키워드 자동매칭 · 감리 법규는 2023+ 가중. 원본 PDF와 대조하세요._",
        "",
    ]
    if not questions:
        lines.append("_매칭된 기출이 적습니다. 같은 과목 최근 기출을 로컬 `기출문제/ocr`에서 확인하세요._")
    for i, q in enumerate(questions, 1):
        lines.append(f"### 기출 {i}. {q['year']}년 {q['qnum']}번")
        lines.append("```")
        lines.append(q["text"].strip())
        lines.append("```")
        lines.append("")
    lines += [
        "## 변형 연습 (직접 작성)",
        "- 숫자/주체/시점/옳고그름만 바꾼 유사문항 1개:",
        "- 정답·근거:",
        "",
        "## 오답 메모",
        "- 오답사유(개념/함정/법규개정/계산):",
        "- 다음 복습일:",
        "",
        f"로컬 파일: `notion/토픽콘텐츠/{subject}/{topic_row.get('추천순서')}_{safe_name(topic)}.md`",
    ]
    return "\n".join(lines)


def safe_name(s: str) -> str:
    return re.sub(r'[\\/:*?"<>|]', "_", s)


def notion_body(md: str) -> str:
    """Trim for Notion page body size; keep checklists + theory + up to N questions."""
    # Notion MCP has practical size limits — keep ~12k chars
    if len(md) <= 12000:
        return md
    return md[:12000] + "\n\n…(전문은 로컬 토픽콘텐츠 md 참고)"


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    topics = load_topics()
    all_q: list[dict] = []
    for path in sorted(EXAM_OCR.glob("*.txt")):
        if "status" in path.name:
            continue
        # Prefer clean A형 / 문제지; include 2016 answer file for volume
        if path.name.startswith("2025년 감리기출문제"):
            # OCR noisy but may help; include with lower trust
            pass
        qs = parse_exam_file(path)
        all_q.extend(qs)
        print(f"parsed {path.name}: {len(qs)} questions")

    print(f"TOTAL questions: {len(all_q)}")
    by_subj = defaultdict(int)
    for q in all_q:
        by_subj[q["subject"]] += 1
    print(dict(by_subj))

    manifest = {"topics": [], "priority_updates": [], "create_pages": []}
    for row in topics:
        topic = row["주제"]
        subject = row["과목"]
        # normalize subject key from CSV
        subj_key = subject.replace(" ", "")
        if subj_key == "감리및사업관리" or "감리" in subject:
            subj_key = "감리및사업관리"
        elif "소프트웨어" in subject:
            subj_key = "소프트웨어공학"
        elif "시스템" in subject:
            subj_key = "시스템구조"
        elif "데이터" in subject:
            subj_key = "데이터베이스"
        elif "보안" in subject:
            subj_key = "보안"
        row = dict(row)
        row["과목"] = subj_key

        qs = pick_questions(all_q, topic, subj_key, limit=6)
        lec = lecture_snippets(topic, subj_key)
        md = render_markdown(row, qs, lec)
        subdir = OUT_DIR / subj_key
        subdir.mkdir(parents=True, exist_ok=True)
        fname = f"{row.get('추천순서', '0')}_{safe_name(topic)}.md"
        fpath = subdir / fname
        fpath.write_text(md, encoding="utf-8")

        body = notion_body(md)
        entry = {
            "topic": topic,
            "subject": subj_key,
            "order": row.get("추천순서"),
            "path": str(fpath.relative_to(ROOT)).replace("\\", "/"),
            "question_count": len(qs),
            "notion_markdown": body,
        }
        manifest["topics"].append(entry)
        page_id = PRIORITY_PAGES.get(topic)
        if page_id:
            manifest["priority_updates"].append({"page_id": page_id, "topic": topic, **entry})
        else:
            hub = SUBJECT_HUBS.get(subj_key)
            manifest["create_pages"].append({"parent_page_id": hub, "title": f"{row.get('추천순서')}. {topic}", **entry})

    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {len(manifest['topics'])} packs -> {OUT_DIR}")
    print(f"priority updates: {len(manifest['priority_updates'])}, creates: {len(manifest['create_pages'])}")


if __name__ == "__main__":
    main()
