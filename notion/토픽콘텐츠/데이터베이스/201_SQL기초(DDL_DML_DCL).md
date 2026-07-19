> 과목: **데이터베이스** · 추천순서 **201** · 중요도 **5**

## 학습 체크
- [ ] 이론 요약 암기
- [ ] 교재 searchable PDF 해당 단원 정독
- [ ] 아래 기출 풀이
- [ ] 변형 1~2문항
- [ ] 오답노트 정리

## 이론 요약 (단권화)
**핵심**
- DDL: CREATE/ALTER/DROP
- DML: SELECT/INSERT/UPDATE/DELETE
- DCL: GRANT/REVOKE, TCL: COMMIT/ROLLBACK
- NULL, DISTINCT, ORDER BY 기본

## 교재 OCR 참고 발췌
(출처: 2026_DB(1).txt)
해석관계대수 ( 일반집합 , 순수관계연산 ), 관계해석언어관계형한구조적질
SQL Fag Deol Ie AAA = | DDL,DML, DCL, VIEW, #2 SQL, PL/SQL
[8 성능 ( 튜닝 ) | HOMO 성능 SSS A) on 조인기법 , 질의어처리 , 파티션 , 반정규화한튜닝기법 " " " "
회복히래 .
데이터베이스백업및회복 | COLE] 백업및회복기법백업 , 마이그레이션 , 로그 ( 지연 , 즉시 )/ 아 !@0<『00『/ 그림자페이지관리 . 트랜잭션의동시성저 , .
' 병행제어 DBMS =e | 동시성제 ACID, Locking, 2PL, Timestamp, Deadlock, 고립수준어를위한기법데이터스를보호하는 Ｌ
peor | 압이

(출처: 2026_DB(2).txt)
rd_degree’ ;

-262-


===== PAGE 103 =====

202664 Cit]

5.3 데이터베이스의 SF

가공

2) 객체 - 관계데이터베이스와 50Ｌ

(2) 테이블상속
＊ 테이블이모두 17069 13616 이어야함
> CREATE TABLE ~ OF ~ 로정의

+ Super/Sub 테이블에정의된 type0| Super/Sub 1006 으로정의되어있어야 Bt.

> 테이블 , 타입모두 414068 를 Saf 정의되었을때상속을의미함

(3) 참조 Ete] (REF)

* 참조타입의값은객체지향시스템의객체식별자와같이각투플을참조할수있게해줌

> REF 타입이용
* AAS 참조하기위해 oid 필요하며 ,
* 자기참조애트리뷰트에명

## 기출 본문 (토픽 매칭)
_키워드 자동매칭 · 감리 법규는 2023+ 가중. 원본 PDF와 대조하세요._

### 기출 1. 2017년 69번
```
69. 사용자 U1이 생성한 EMPLOYEE(Eno, Name, Salary) 테이블에 
대해 다음의 SQL 명령을 순서대로 실행할 때, 권한 부여 
에러가 발생하는 위치를 모두 모아놓은 것은? 
     
1
U1: GRANT INSERT, DELETE ON EMPLOYEE TO U2;
2
U1: GRANT SELECT ON EMPLOYEE TO U3 WITH 
GRANT OPTION; 
3
U2: GRANT INSERT ON EMPLOYEE TO U4;
4
U3: GRANT SELECT ON EMPLOYEE TO U5;
5
U5: GRANT SELECT ON EMPLOYEE TO U6;
6
U1: GRANT SELECT ON EMPLOYEE TO U6;
7
U1: REVOKE SELECT ON EMPLOYEE FROM U3;
8
U6: SELECT * FROM EMPLOYEE;
9
U5: SELECT * FROM EMPLOYEE;
10
U6: UPDATE EMPLOYEE SET Salary = Salary * 1.1;
      ① 2, 3, 5              ② 3, 5, 10 
      ③ 3, 5, 9, 10          ④ 3, 5, 8, 9, 10
```

### 기출 2. 2016년 62번
```
62. SQL 문으로 테이블 DEPT와 EMP를 생성하고 뷰 
EMPDEPT를 생성하였다. 뷰 생성과 투플 삽입 후 
아래 문장을 실행했을 때 오류가 발생하지 않는 것은?
(SQL 문)
CREATE TABLE DEPT(
DEPTNO INTEGER PRIMARY KEY,
DNAME VARCHAR(14) NOT NULL,
LOC 
VARCHAR(13) 
);  
INSERT INTO DEPT VALUES(10, 'sales', 'seoul');
CREATE TABLE EMP (
EMPNO INTEGER PRIMARY KEY,
ENAME VARCHAR(10),
JOB 
VARCHAR(9),
DEPTNO INTEGER REFERENCES DEPT(DEPTNO)
);
INSERT INTO EMP VALUES(1, 'park', 'managing', 10);
CREATE VIEW EMPDEPT AS 
SELECT ENAME, DNAME, JOB, DEPT.DEPTNO
FROM EMP, DEPT
WHERE EMP.DEPTNO=DEPT.DEPTNO;
  ① INSERT INTO EMPDEPT VALUES ('kim', 'sales', 
'managing', 10);
  ② CREATE VIEW EMPDNAME AS SELECT ENAME, DNAME 
FROM EMPDEPT;
  ③ CREATE INDEX E_01 ON EMPDEPT(ENAME); 
  ④ UPDATE EMPDEPT SET DEPTNO=20 WHERE JOB LIKE 
'managing';
```

### 기출 3. 2023년 70번
```
70. 다음 SQL 구문은 테이블 STUDENT에 대한 SELECT
와 UPDATE 권한을 admuser에게 부여하는 기능을 
한다. 그런데 이때 권한을 부여받은 admuser가 
다른 사용자에게 SELECT나 UPDATE 권한을 다시 
부여할 수 있도록 하기 위해서 (가)에 들어갈 
구문으로 가장 옳은 것은?
GRANT SELECT, UPDATE ON STUDENT TO admuser (가);
  ① WITH OPTION GRANT  ② WITH OPTION REGRANT
  ③ WITH GRANT OPTION  ④ WITH REGRANT OPTION
```

### 기출 4. 2019년 51번
```
51. 다음은 두 릴레이션 R(A,B,C)과 S(C,D)를 SQL로 
정의한 것이다. 두 테이블에 대한 데이터 조작 
연산과 관련된 설명 중 옳은 것을 모두 고르시오. 
(2개 선택)
CREATE TABLE R
(A INT NOT NULL, B CHAR(5), C INT, PRIMARY 
KEY(A), FOREIGN KEY(C) REFERENCES S(C) 
      ON DELETE SET NULL
      ON UPDATE CASCADE);
CREATE TABLE S
(C INT NOT NULL, D CHAR(5), PRIMARY KEY(C));
 
  ① 테이블 R의 투플은 테이블 S의 상태와 무관하
게 삽입이 가능하다.
  ② 테이블 S의 투플은 테이블 R의 상태와 무관하
게 삽입이 가능하다.
  ③ 테이블 S의 C의 값이 갱신되면 테이블 R의 C의 
값도 파급해서 갱신된다.
  ④ 테이블 S의 투플이 삭제되면 이 투플을 참조하
는 R의 투플도 파급해서 삭제된다.
```

### 기출 5. 2018년 63번
```
63. 다음과 같은 SQL문을 연속적으로 실행하여 STUDENT 
테이블을 생성한 다음, 2개의 투플을 삽입하고, 
CSTUDENT 뷰를 생성하였다. CSTUDENT 뷰에 데이터
를 삽입하는 SQL문 중 삽입이 되지 않는 것은?
CREATE TABLE STUDENT (SNO INT NOT NULL, NAME VARCHAR(10), 
YEAR INT, DEPT VARCHAR(10), PRIMARY KEY (SNO) );
INSERT INTO STUDENT VALUES (1001, 'KIM', 4, 'COMPUTER');
INSERT INTO STUDENT VALUES (1002, 'LEE', 4, 'COMPUTER');
CREATE VIEW CSTUDENT (SNO, NAME, YEAR) 
        AS SELECT SNO, NAME, YEAR
    
   FROM STUDENT WHERE DEPT = 'COMPUTER';
  ① INSERT INTO CSTUDENT VALUES (1003, 'PARK', 3);
  ② INSERT INTO CSTUDENT (SNO, NAME) VALUES (1003, 'PARK');
  ③ INSERT INTO CSTUDENT (SNO, YEAR) VALUES (1003, 3);
  ④ INSERT INTO CSTUDENT (NAME, YEAR) VALUES ('PARK', 3);


===== PAGE 14 =====

- 14 -
```

### 기출 6. 2017년 59번
```
59. 다음의 데이터베이스에서“3명 이상의 사원이 근무하는 
각 부서에서 부서 번호, 부서 이름, 그리고 그 부서에서 
연봉이 4만불 이상인 사원의 수를 검색하라”는 질의를 
SQL로 올바르게 표시한 것은? 
EMPLOYEE(Name, Ssn, Salary, Sex, Dno)
DEPARMENT(Dname, Dnumber, Mgr_ssn)
  ① SELECT Dnumber, Dname, COUNT(*)
     FROM   DEPARTMENT, EMPLOYEE
     WHERE Dnumber = Dno AND 
             Salary >= 40000 AND
             Dno IN (SELECT Dno
                 FROM EMPLOYEE
                 GROUP BY Dno
                 HAVING COUNT(*) > 2)
     GROUP BY Dnumber;
  ② SELECT Dnumber, Dname, COUNT(*)
     FROM   DEPARTMENT, EMPLOYEE
     WHERE Dnumber = Dno AND 
             Salary >= 40000 AND
             COUNT(*) > 2
     GROUP BY Dnumber, Dname;
  ③ SELECT Dnumber, Dname, COUNT(*)
     FROM   DEPARTMENT, EMPLOYEE
     WHERE Dnumber = Dno AND 
             Salary >= 40000 AND
             Dno IN (SELECT Dno
                 FROM EMPLOYEE
                 GROUP BY Dno
                 HAVING COUNT(*) > 2)
     GROUP BY Dnumber, Dname;
  ④ SELECT Dnumber, Dname, COUNT(*)
     FROM   DEPARTMENT, EMPLOYEE
     WHERE Dnumber = Dno AND 
             Dno IN (SELECT Dno
                 FROM EMPLOYEE
                 WHERE Salary >= 40000
                 GROUP BY Dno
                 HAVING COUNT(*) > 2)
     GROUP BY Dnumber, Dname; 
(SQL CREATE, INSERT 문)
CREATE TABLE TEST(A INTEGER, B VARCHAR(10));
INSERT INTO TEST VALUES (1, 'kim');
INSERT INTO TEST VALUES (2, '   ');
INSERT INTO TEST VALUES (3, NULL);
INSERT INTO TEST VALUES (4, 'park');
INSERT INTO TEST VALUES (5, NULL);
INSERT INTO TEST VALUES (6, 'lee');
(Oracle DBMS의 SQL 문)
SELECT X, X-Y, Z
FROM (SELECT COUNT(*) AS X, COUNT(B) AS Y, 
        COUNT(CASE WHEN B IS NOT NULL AND LTRIM(B) IS NULL 
        THEN '1' END) AS Z
        FROM TEST) T;
(SQL Server DBMS의 SQL 문)
SELECT X, X-Y, Z
FROM (SELECT COUNT(*) AS X, COUNT(B) AS Y, 
        COUNT(CASE WHEN B IS NOT NULL AND LEN(LTRIM(B)) = 0 
        THEN '1' END) AS Z
        FROM TEST) T;


===== PAGE 14 =====

- 14 -
```

## 변형 연습 (직접 작성)
- 숫자/주체/시점/옳고그름만 바꾼 유사문항 1개:
- 정답·근거:

## 오답 메모
- 오답사유(개념/함정/법규개정/계산):
- 다음 복습일:

로컬 파일: `notion/토픽콘텐츠/데이터베이스/201_SQL기초(DDL_DML_DCL).md`