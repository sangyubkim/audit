> 과목: **데이터베이스** · 추천순서 **205** · 중요도 **5**

## 학습 체크
- [ ] 이론 요약 암기
- [ ] 교재 searchable PDF 해당 단원 정독
- [ ] 아래 기출 풀이
- [ ] 변형 1~2문항
- [ ] 오답노트 정리

## 이론 요약 (단권화)
**핵심**
- ACID: 원자성·일관성·고립성·지속성
- 스케줄·직렬가능성, 락/2PL, 교착
- 고립수준(Read Uncommitted~Serializable)
- Dirty/Nonrepeatable/Phantom

## 교재 OCR 참고 발췌
(출처: 2026_DB(1).txt)
COLE] 백업및회복기법백업 , 마이그레이션 , 로그 ( 지연 , 즉시 )/ 아 !@0<『00『/ 그림자페이지관리 . 트랜잭션의동시성저 , .
' 병행제어 DBMS =e | 동시성제 ACID, Locking, 2PL, Timestamp, Deadlock, 고립수준어를위한기법데이터스를보호하는 Ｌ
peor | 압이터베이스름보호하는보 | 접근통제모델 , ㅇ 2018@4 야 6, 283}(API/Plugin)
안성기법
Al 활용을 。_아* 끄으옌정정보분석 o~ Soe tre Tere 닝 , 정보검색 , 검색엔데이터베이스정보분석보분석기법 DW, DM, 데이터마이닝 , 정보검색 , 검색엔진응용 08 응용다양한 DB 종류및데이터베 | ORDB/OO

(출처: 2026_DB(2).txt)
===== PAGE 1 =====

2) 트랜잭션의상태

… 데이터베이스를접근하여갱신연산을수행하는트랜잭션은다음과같은다섯가지상태중의어느하나에속하게됨

i) SS (Active) 트랜잭션실행시작 or 실행중인상태

2 부분완료 ( ㅁ 313110 Committed) : 트랜잭션마지막명령문을실행한직후의상태

ㅎ 완료 (00001660) : 트랜잭션성공으로 Commit 수행한상태

ㅇ 실패 (681100) : 트랜잭션의 Statement 처리실패상태

© H3|(Aborted) : 트랜잭션이실패하여 Rollback 수행한상태성공
Partially ae "

## 기출 본문 (토픽 매칭)
_키워드 자동매칭 · 감리 법규는 2023+ 가중. 원본 PDF와 대조하세요._

### 기출 1. 2019년 62번
```
62. 트랜잭션에 관한 다음 설명 중 가장 적절하지 
않은 것은?
  ① 트랜잭션의 성질을 나타내는 용어로 ACID를 사
용한다.
  ② 트랜잭션이 로크(lock)를 사용하면 교착상태
(deadlock)는 발생하지 않는다.
  ③ 트랜잭션이 읽기만 할 경우 공유 로크(shared 
lock)를 사용한다
  ④ 트랜잭션의 고립수준을 높이면 트랜잭션의 동
시성이 낮아진다.
```

### 기출 2. 2019년 69번
```
69. 다음은 데이터베이스 특징 중에서 데이터 공유
에 대한 설명이다. (가)와 (나)에 들어갈 용어
를 바르게 짝 지은 것은?
여러 사용자가 동시에 사용하더라도 데이터의 일관
성(consistency)을 보장하기 위해 ( 가 ) 기능을 
제공한다.
데이터베이스 작업을 수행하는 단위 프로세스를 ( 나 ) 
(이)라고 하며, ( 나 )의 주요 성질로는 고립성과 
원자성이 있다.
  ① (가) 데이터 무결성 (나) 스레드
  ② (가) 데이터 무결성 (나) 트랜잭션
  ③ (가) 동시성 제어   (나) 트랜잭션
  ④ (가) 동시성 제어   (나) 스레드
```

### 기출 3. 2023년 66번
```
66. 다음 그림은 트랜잭션의 동시성 제어에서 격리
성(isolation)을 나타내는 예로써, 트랜잭션 
T1, T2가 ➀~➄ 순서대로 수행할 때 생길 수 있
는 현상으로 가장 적절한 것은?
T1
T2
➀ SELECT 도시, COUNT(*)
   FROM 고객
   GROUP BY 도시;
 
➁ INSERT INTO 고객
  (고객번호, 이름, 도시, 나이)
  VALUES (3, ‘김민재’, 
‘통영’, 27);
➂ COMMIT;
➃ SELECT 나이, COUNT(*)
   FROM 고객
   GROUP BY 나이;
➄ COMMIT;
  ① 오손 데이터 읽기(dirty read)
  ② 유령 데이터 읽기(phantom read)
  ③ 연쇄 데이터 읽기(cascading read)
STUDENT(Sno, Sname, Year, Dept)
ENROLL(Sno, Cno, Grade)
CREATE TABLE EMPLOYEE (
Name VARCHAR(15) NOT NULL, 
Ssn CHAR(9) NOT NULL,
PRIMARY KEY (Ssn) );
CREATE TABLE DEPENDENT (
Essn CHAR(9) NOT NULL, 
Name VARCHAR(15) NOT NULL,
PRIMARY KEY(Essn, Name),
FOREIGN KEY(Essn) REFERENCES EMPLOYEE(Ssn) );
가. SELECT
E.Name
FROM
EMPLOYEE AS E
WHERE
E.Ssn IN (SELECT Essn FROM DEPENDENT AS D
WHERE E.Name=D.Name );
나.SELECT
E.Name
FROM
EMPLOYEE AS E
WHERE
EXISTS (SELECT * FROM DEPENDENT AS D
WHERE E.Ssn=D.Essn AND E.Name=D.Name );
다. SELECT E.Name
FROM
EMPLOYEE AS E, DEPENDENT AS D
WHERE
E.Ssn=D.Essn AND E.Name=D.Name;


===== PAGE 14 =====

- 14 -
  ④ 직렬 데이터 읽기(serializable read)


===== PAGE 15 =====

- 15 -
```

### 기출 4. 2021년 62번
```
62. 다음과 같은 특징을 가지는 
데이터베이스 
 
NoSQL 
유형으로 가장 적절한 것은?

관계 데이터 모델과 비슷하게 데이터는 물론 
데이터 간의 관계를 표현하는데 적합하다.

다른 
모델과 달리 트랜잭션을 통해 
를
NoSQL 
ACID
 
지원하며 클러스터 환경에는 적합하지 않다.

연관 데이터를 추천해주거나 소셜 네트워크에
서친구 찾기 질의를 효율적으로 수행하는데 
 
적합하다.
그래프 기반
데이터베이스
  
(graph-based) 
① 
컬럼 기반
데이터베이스
  
(column-based) 
② 
문서 기반
데이터베이스
  
(document-based) 
③ 
키값
데이터베이스
  
-
(key-value) 
④ 


===== PAGE 16 =====

- 16 -
다음과 같은 
릴레이션이 있다고 하자
```

### 기출 5. 2021년 63번
```
63. 
EMPLOYEE 
.
 EMPLOYEE
ENO
ENAME
MANAGER
1001
KIM
1003
1002
PARK
1006
1003
LEE
1006
1004
CHO
1002
1005
CHOI
1006
1006
YOO
∧
릴레이션에 대해 다음과 같은 질의문을 사
EMPLOYEE 
용하여 자체 조인
을 실행했을 때
실행 
(self join)
, 
결과로 나타나지 않는것은
 
?
SELECT E.ENAME, M.ENAME 
FROM EMPLOYEE E, EMPLOYEE M 
WHERE E.MANAGER = M.ENO;
E.ENAME
M.ENAME
①
KIM
LEE
②
PARK
KIM
③
CHO
PARK
④
CHOI
YOO
동시성 제어를 하지 않고 다수의 트랜잭션을 동
```

### 기출 6. 2020년 59번
```
59. ANSI/ISO SQL 표준(SQL92)에서 정의한 트랜잭션의 
고립성 단계(isolation level)에 따라 발생 가능한 
비일관성(inconsistency)의 현상을 아래 표와 같이 
정리하였다. 빈칸 Ⓐ, Ⓑ, Ⓒ에 차례로 들어갈 
내용으로 맞게 구성된 것은?
  ① 발생 가능, 발생 가능, 발생 가능
  ② 발생 가능, 발생 가능, 발생 불가능
  ③ 발생 가능, 발생 불가능, 발생 불가능
  ④ 발생 불가능, 발생 불가능, 발생 불가능
```

## 변형 연습 (직접 작성)
- 숫자/주체/시점/옳고그름만 바꾼 유사문항 1개:
- 정답·근거:

## 오답 메모
- 오답사유(개념/함정/법규개정/계산):
- 다음 복습일:

로컬 파일: `notion/토픽콘텐츠/데이터베이스/205_트랜잭션·ACID·동시성.md`