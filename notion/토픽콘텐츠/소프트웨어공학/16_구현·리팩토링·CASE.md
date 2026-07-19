> 과목: **소프트웨어공학** · 추천순서 **16** · 중요도 **2**

## 학습 체크
- [ ] 이론 요약 암기
- [ ] 교재 searchable PDF 해당 단원 정독
- [ ] 아래 기출 풀이
- [ ] 변형 1~2문항
- [ ] 오답노트 정리

## 이론 요약 (단권화)
**핵심**
- 리팩토링: 외부 동작 유지, 내부 구조 개선
- CASE: 상위/하위 CASE, 산출물 자동 지원
- 프레임워크·라이브러리·코드표준

## 교재 OCR 참고 발췌
(출처: 2026_소프트웨어공학1(1).txt)
어 , SW 프레임워크 , 재공학 , 리팩토링
SW 에오류가결함을발견하는 aI 히테스트아아인이아으아긍랑견하블랙박스테스트 , 화이트박스테스트 , 단위 / 통합테스트개발이종료되어인도된 9// 를 " _
유지보수및운영저장아글랑으아느도 = … | 유지보수 aS, 유지보수절차 , 7 거버넌스고프로젝트의시작과끝전과정에 _ | 。 포프로젝트공통 2a 공통적으로 wage 것늘 | 형상관리 , SIRS OS BE, 프로세스표준 )

// 개
AI

HEM HARASS 정감완정규과정에서소공 1 로분류함 .



===== PAGE 4 =====

2026 년시험대비토픽분류체계 - NIA 감리사필기시힘출제분야

(출처: 2026_소프트웨어공학1(2).txt)
음료를만든다 .

컵에따른다 .

een

2. 커피를넣는다 . 2. 레몬을넣는다 .
3. 커피를만든다 . 3. 홍차를만든다 .

-237-


===== PAGE 54 =====

<15> Command ( 38S 클래스로부여 )

- 요청을객체의형태로캡슬화하여작업을요청한쪽과그참여객체 aS
작업을처리한 SS 분리시킬수있게한패턴 Command | - 어떠한특정요청정보를담고있는추상객체

Concrete | - 처리객체에정의된오퍼레이션을호출하도록
Command execute()E 구현

COMMAND

- ConcreteCommand 객체를생성하고그것의

Client Receivers 432
i 2 > Invoker - 2H (request)S

## 기출 본문 (토픽 매칭)
_키워드 자동매칭 · 감리 법규는 2023+ 가중. 원본 PDF와 대조하세요._

### 기출 1. 2021년 38번
```
38. 다음 익스트림 프로그래밍
의
(eXtreme programming)
실무에 
 
대한 설명 중 가장 적절하지 않은것은
 
?
단순한 설계
는 설계를 간결하게 
  
(simple design)
① 
유지하여 미래의 잠재적 변경에 대비하는 것이다.
  ② 공동 소유권
은 개발자들이
(collective ownership)
 
코드에 대한 공동 책임을 지며
모든 개발자가 
, 
어떤 코드라도 변경할 수 있다는 것이다.
  ③ 연속적 통합
은 특정 
(continuous integration)
작업이 끝나면 바로 전체 시스템에 통합되며
통합
, 
 
후에는 모든 테스트를 통과해야 한다는 것이다.
  ④ 리팩토링
은 코드 개선 사항이 발견
(refactoring)
되면 코드를 지속적으로 개선하는 것이며
이를 
, 
통하여 코드가 단순하고 유지보수하기 쉽게 된다.
```

### 기출 2. 2025년 40번
```
40. ITIL 4는IT 서비스관리의프레임워크이다. ITIL
Service Value System(SVS)에서는14개의General
Management Practices, 17개의Service Management
Practices,
그리고
3개의
Technical
Management
Practices를포함한다. 다음중Service Management
Practices로가장적절하지않은것은?
①Business Analysis
②Change Control
③IT Asset Management
④Software Deployment and Management
```

### 기출 3. 2025년 49번
```
49. 다음코드와같이스위치문에서분류코드종류에
따라객체가다른동작을하는코드에적용한리팩토링
기법으로가장적절한것은?
pubic class Shape {
private final int _typecode;
...
public void draw() {
switch (_typecode) {
case TYPECODE_LINE:
...
break;
case TYPECODE_RECTANGLE:
...
break;
case TYPECODE_OVAL:
...
break;
default:
;
}
}
...
}
pubic abstract class Shape {
private final int _typecode;
...
public abstract void draw();
}
public class ShapeLine extends Shape {
...
@Override public void draw() {
...
}
}
public class ShapeRectangle extends Shape {
...
@Override public void draw() {
...
}
}
public class ShapeOval extends Shape {
...
@Override public void draw() {
...
}
}
①Pull Up Method
②Replace Type Code with Class
③Replace Parameter with Method
④Replace Type Code with Subclasses
```

### 기출 4. 2024년 32번
```
32. 다음의 코드에 적용된 코드 리팩토링 기법으로 
가장 적절한 것은? 
<적용 전>
int increment(int inValue, int Qty, int amount) {
  if (inValue > 50) inValues++;
  ....
<적용 후>
int increment(int inValue, int Qty, int amount) {
  int grade = inValue;
  if (inValue > 50) grade++;
  ....
  ① 임시변수 분리 기법(Split temporary variable) 
  ② 매개변수 할당 제거 기법(Remove assignments 
to parameters)
  ③ 중간자 제거 기법(Remove middle man) 
  ④ 조건 다형성 대체 기법(Replace conditional with 
polymorphism)
```

### 기출 5. 2024년 40번
```
40. 다음 중 코드 스멜과 이를 해결하기 위한 리팩토링 
방법을 가장 적절하게 연결한 것만으로 짝지은 것은?
  ① (가) - (a), (다) - (c)
  ② (가) - (b), (다) - (d)
  ③ (나) - (a), (라) - (d)
  ④ (나) - (b), (라) - (c)
```

### 기출 6. 2024년 41번
```
41. 다음 Python 프로그램의 출력 결과로 가장 적절한 것은?
language = ['python', 'java', 'go', 'ruby', 'c']
pop = language.pop()
pop2 = language.pop(1)
language.insert(1, pop)
language.insert(2, pop2)
print(language.index('go'))
  ① 3
② 2
  ③ 1
④ 0
코드 스멜
리팩토링
(가) 다른 클래스를 지나
치게 애용 (Feature 
Envey)
(a) 여러 클래스에 흩어
진 유사한 기능을 
한 곳으로 모은다.
(나) 여러 클래스를 동시
에 
수정 
(Shotgun 
Surgery)
(b) 메소드를 그들이 애
용하는 데이터가 있
는 클래스로 옮긴다.  
(다) 유사 데이터의 중복
(Data Clumps)
(c) 다형성으로 바꾼다. 
(같은 메소드를 가진 
여러 개의 클래스를 
구현한다.)
(라) 너무 많은 Switch, if 
문장
(d) 해당 데이터들을 독
립된 클래스로 정의
한다.


===== PAGE 8 =====

- 8 -
```

## 변형 연습 (직접 작성)
- 숫자/주체/시점/옳고그름만 바꾼 유사문항 1개:
- 정답·근거:

## 오답 메모
- 오답사유(개념/함정/법규개정/계산):
- 다음 복습일:

로컬 파일: `notion/토픽콘텐츠/소프트웨어공학/16_구현·리팩토링·CASE.md`