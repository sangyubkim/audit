> 과목: **데이터베이스** · 추천순서 **202** · 중요도 **5**

## 학습 체크
- [ ] 이론 요약 암기
- [ ] 교재 searchable PDF 해당 단원 정독
- [ ] 아래 기출 풀이
- [ ] 변형 1~2문항
- [ ] 오답노트 정리

## 이론 요약 (단권화)
**핵심**
- JOIN 종류(INNER/LEFT/RIGHT/FULL), 셀프조인
- 서브쿼리(상관/비상관), EXISTS
- VIEW: 논리표, 보안·단순화 / 갱신 제한
- GROUP BY·HAVING·집계

## 교재 OCR 참고 발췌
(출처: 2026_DB(1).txt)
===== PAGE 116 =====

Part3. 데이터베이스언어

3.1 관계연산

3.2 SQL2| 개요
3.3 DDL

3.4 DML
3.5 DCL
3.6 VIEW
3.7 삽입 SQL

-114-


===== PAGE 117 =====

2026 년대비정규과정언어 SOF 기출 BA ( 전체중 26 % 기출됨분류 . 출제된토픽 .
ㅣ 819 롭그튤찮효쿰붓욤놔흡데이관계대수 1|2|1 1
터엔조인연산 1 1 1|1|2|1
너차수 , 카디날리티계산 1 1 1 1

데이터언어 1 1
SQL 기본문법 ( 민구현 ) 1 1 1
관계대수구현 1

언어실행가능뷰 1 1 1
권한부여 / 회수 1|1 1|1

SQL 실행결과차수 / 카디날리티 1 111 1

SQL 의미해석 1 1|2|1|1|2|2|3|1
실

(출처: 2026_DB(2).txt)
태 | - 서브쿼리비내포화
Rewriter) | 로 SQLO| 모양 Wet - pee bos
- 사용자정의바인드수엿보기
- CBO HS 계산 SA 의 | _ 태 si
" 히 - 선택도 |
비용산정기 | 해다양한실행 we 중가 | ey iy
(Estimator) | 장높은성능의실행계획을 | . ye cosy /
찾아주는알고리즘닐실행계획 ㅣ 、 FAM 쿼리를처리할수생성기 | LE AS 가능한실행계획 | - 적응적탐색슬인을선별하고비교검토를거 | - 경험적탐색
(Plan | 쳐가장최소의비용을가지 | - 초기치선택는것을선택

- Soft Parsing — Generator)

ad

* Hard parsing: SASH 접근 + 실행계획생성불필요한

## 기출 본문 (토픽 매칭)
_키워드 자동매칭 · 감리 법규는 2023+ 가중. 원본 PDF와 대조하세요._

### 기출 1. 2025년 57번
```
57.
다음은고객(customer)과주문(orders) 릴레이션이다.
밑줄친속성은기본키를나타낸다. 다음중결과가
다른하나는무엇인가?
 ① SELECT cs.custid, cs.name,
SUM(od.saleprice) total_sales
FROM customer cs
LEFT JOIN orders od ON cs.custid = od.custid
GROUP BY cs.custid, cs.name;
 ②SELECT cs.custid, cs.name,
(SELECT SUM(saleprice) FROM orders od
WHERE cs.custid = od.custid) total_sales
FROM customer cs;
③SELECT cs.custid, cs.name, SUM(od.saleprice) total_sales
FROM customer cs
LEFT JOIN orders od ON cs.custid = od.custid
GROUP BY cs.custid, cs.name
HAVING total_sales >= 0;
④SELECT cs.custid, cs.name, s
FROM customer cs
LEFT JOIN (SELECT custid, SUM(saleprice) AS s
FROM orders GROUP BY custid) od
ON cs.custid = od.custid;
```

### 기출 2. 2022년 58번
```
58. 아래의 country 테이블과 city 테이블에 대한 SQL 
질의가 수행될 때, 생성되는 결과 테이블의 차수
(degree)와 카디널리티(cardinality)로서 옳은 것은?
country
id
country_name
country_name_eng
country_code
1
Deutschland
Germany
DEU
2
Srbija
Serbia
SRB
3
Hrvatska
Croatia
HRV
4
United States of America
United States of America
USA
5
Polska
Poland
POL
6
España
Spain
ESP
7
Rossiya
Russia
RUS
city
id
city_name
lat
long
country_id
1
Berlin
52.520008
13.404954
1
2
Belgrade
44.787197
20.457273
2
3
Zagreb
45.815399
15.966568
3
4
New York
40.730610
-73.935242
4
5
Los Angles
34.052235
-118.243
4
6
Warsaw
52.237049
21.017532
5
  ① 차수: 1, 카디널리티: 4
  ② 차수: 1, 카디널리티: 5
  ③ 차수: 2, 카디널리티: 4
  ④ 차수: 2, 카디널리티: 5
가. 주문 릴레이션에 주문번호 ‘1003’인 투플을 삽
입하면서 주문고객으로 ‘C004’를 입력
나. 주문 릴레이션에 주문번호 ‘1003’인 투플을 삽
입하면서 주문고객으로 NULL을 입력
다. 고객 릴레이션에서 고객아이디가 ‘C001’인 투
플을 삭제
라. 고객 릴레이션에서 고객아이디가 ‘C003’인 투
플을 삭제
SELECT country.country_name, COUNT(city.lat)
FROM city INNER JOIN country 
     ON city.country_id = country.id
GROUP BY country.country_name
HAVING COUNT(city.lat) <= 1;
empno
ename
job
mgr
deptno
7839
KING
PRESIDENT
NULL
NULL
7698
BLAKE
MANAGER
7839
30
7782
CLARK
MANAGER
7839
10
7566
JONES
MANAGER
7839
20
deptno
dname
10
ACCOUNTING
20
RESEARCH
30
SALES
40
OPERATIONS


===== PAGE 14 =====

- 14 -
```

### 기출 3. 2025년 59번
```
59. 프로야구선수(일련번호, 이름, 소속팀, 연봉) 릴레이션에
L 소속팀선수가10명, H 소속팀선수가40명, K 소속팀
선수가30명, 소속팀이정해지지않은선수가20명으로
구성되어있을때, 가, 나, 다의실행결과카디날
리티(cardinality)로옳은것은?
가. SELECT 소속팀FROM 선수;
나. SELECT DISTINCT 소속팀FROM 선수;
다. SELECT 소속팀, COUNT(*) FROM 선수
GROUP BY 소속팀HAVING COUNT(*) >= 20 ;
①가: 80
나: 3
다: 2
②가: 80
나: 3
다: 3
③가: 100
나: 4
다: 3
④가: 100
나: 4
다: 4
```

### 기출 4. 2025년 65번
```
65. 다음과같은student 릴레이션이있다고하자.
s_id(학번)
year(학년)
dept(학과)
1001
1
전기공학과
1002
3
전자공학과
1003
2
전기공학과
1004
1
컴퓨터공학과
1005
2
전기공학과
1006
4
전자공학과
1007
1
컴퓨터공학과
이릴레이션에대해전기공학과3명, 전자공학과2명,
컴퓨터공학과2명으로인원을계산하는뷰를정의하려고
할때, 다음중가장적절하게정의된뷰는?
①CREATE VIEW size(year, t_size)
AS SELECT year, count(*) FROM student;
②CREATE VIEW size(year, t_size)
AS SELECT year, count(*) FROM student GROUP BY year;
③CREATE VIEW size(dept, t_size)
AS SELECT dept, count(*) FROM student;
④CREATE VIEW size(dept, t_size)
AS SELECT dept, count(*) FROM student GROUP BY dept;
CREATE TABLE EMPLOYEE
(ENO INT NOT NULL,
Name VARCHAR(15) NOT NULL,
Super_ENO INT,
DNO INT NOT NULL DEFAULT 1,
PRIMARY KEY(ENO),
CONSTRAINT EMPSUPERFK FOREIGN KEY
(Super_ENO) REFERENCES EMPLOYEE(ENO)
ON DELETE SET NULL ON UPDATE CASCADE,
CONSTRAINT EMPDEPTFK FOREIGN KEY (DNO)
REFERENCES DEPARTMENT(DNO)
ON DELETE SET DEFAULT
ON UPDATE CASCADE);
69, 15, 110, 90, 20, 120, 40, 125


===== PAGE 15 =====

- 15 -
```

### 기출 5. 2021년 55번
```
55. 
뷰
에 대한 설명 중 옳은 것으로만 짝
SQL 
(view)
지어진 것은?
가
뷰
. 
에 대한 투플의 삽입은 시스템에 의해거부
 
될 수 있다.
나
원본과의 불일치 문제로 인해 뷰 생성 시 
. 
절을 사용할 수 없다
GROUP BY
.
다
집계
함수에 의해 생성된 뷰의 
. 
(aggregation)
경우 일반적으로 갱신을 허용하지 않는다. 
라
실체화된 뷰
를 생성할 경
. 
(materialized view)
우에는 
구문을 사용하고
그렇지 
CREATE VIEW 
, 
않은 뷰를 생성할 경우에는 
구
CREATE TABLE 
문을 사용한다.
가
나
  
, 
① 
가
다
, 
② 
나
라
  
, 
③ 
다
라
, 
④ 
조인 연산은 질의 처리에서 가장 많은 비용이 소
```

### 기출 6. 2020년 63번
```
63. 다음의 릴레이션 Sailors에 대해 어떤 질의를 한 
결과 릴레이션 Results가 나오도록 하는 SQL 질의
로 가장 적절한 것은?
<Sailors>                              
sid
sname
rating
age
22
Dustin
7
45.0
29
Brutus
1
33.0
31
Lubber
8
55.5
32
Andy
8
25.5
58
Rusty
10
35.0
64
Horatio
7
35.0
71
Zorba
10
16.0
74
Horatio
9
35.0
85
Art
3
25.5
95
Bob
3
63.5
<Results>
rating
average
3
44.5
7
40.0
8
40.5
10
35.0
  ① SELECT S.rating, AVG(S.age) AS average
     FROM Sailors S
     GROUP BY S.rating
     HAVING COUNT(*) > 1;
  ② SELECT S.rating, AVG(S.age) AS average
     FROM Sailors S
     WHERE S.age >= 18
     GROUP BY S.rating
     HAVING 1 < (SELECT COUNT(*)
                 FROM Sailors S2
                 WHERE S.rating=S2.rating);
  ③ SELECT S.rating, AVG(S.age) AS average
     FROM Sailors S
     WHERE S.age >= 18
     GROUP BY S.rating
     HAVING 1 < (SELECT COUNT(*)
                 FROM Sailors S2
                 WHERE 
S.rating=S2.rating 
AND 
S2.age >= 18);
  ④ SELECT S.rating, AVG(S.age) AS average
     FROM Sailors S
     GROUP BY S.rating
     HAVING 1 < (SELECT COUNT(*)
                 FROM Sailors S2
                 WHERE S.rating=S2.rating);
①
SELECT   부서번호, AVG(급여)
FROM     사원
GROUP BY 부서번호;
부서번호
AVG(급여)
NULL
3000
1
5000
2
3500
4
3000
5
5000
②
SELECT 사원이름, 급여
FROM   사원 
WHERE 부서번호 IN (SELECT 부서번호 
                     FROM 사원
                     GROUP BY 부서번호
                     HAVING COUNT(*)>=2);
사원이름
급여
홍길동
3000
강감찬
2000
김좌진
4000
이몽령
4000
③
SELECT 사원이름
FROM   사원 E
WHERE 급여 > (SELECT AVG(급여)
       FROM  사원 
     
 WHERE 부서번호 = E.부서번호);
사원이름
김좌진
이순신
④
SELECT   사원이름, 급여
FROM     사원 
WHERE   급여 = (SELECT MAX(급여) 
                  FROM 사원);
사원이름
급여
장영실
5000
이산
5000


===== PAGE 15 =====

- 15 -
```

## 변형 연습 (직접 작성)
- 숫자/주체/시점/옳고그름만 바꾼 유사문항 1개:
- 정답·근거:

## 오답 메모
- 오답사유(개념/함정/법규개정/계산):
- 다음 복습일:

로컬 파일: `notion/토픽콘텐츠/데이터베이스/202_SQL고급(JOIN_서브쿼리_VIEW).md`