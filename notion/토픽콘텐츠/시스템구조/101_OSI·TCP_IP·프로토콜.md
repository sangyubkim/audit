> 과목: **시스템구조** · 추천순서 **101** · 중요도 **5**

## 학습 체크
- [ ] 이론 요약 암기
- [ ] 교재 searchable PDF 해당 단원 정독
- [ ] 아래 기출 풀이
- [ ] 변형 1~2문항
- [ ] 오답노트 정리

## 이론 요약 (단권화)
**핵심**
- OSI 7계층 vs TCP/IP 4계층 대응
- 주요 프로토콜: HTTP/FTP/SMTP(응용), TCP/UDP(전송), IP(인터넷)
- 포트·세션·흐름제어·혼잡제어 개념
- PDU: 비트-프레임-패킷-세그먼트-데이터

## 교재 OCR 참고 발췌
(출처: 2026_시스템구조1(1).txt)
이터링크 AS

. 오류검출과정정 (66)

. 흐름및오류제어 (71)

다중접속 ( 삐미니 016 Access) (78)

이더넷 (Ethernet) (83)

무선랜 (87)

가상랜 (94)

가상사설망 (VPN) (96)

셀방식전화와위성망 (103)

. MPLS(Multi-Protocol Label Switch) (105)
10. ATM (Asynchronous Transfer Mode) (106)
11. SONET(Synchronous Optical Network) (107)

[4] 네트워크층인터넷주소지정 (110)

IP 프로토콜 (118)

ARP / RARP (120)

ICMP(Internet Control Message Protocol) (122)
IGMP(Internet Group Management Protocol) (123)
I

(출처: 2026_시스템구조1(2).txt)
52 =====

5. 텔넷 (Telnet) Z} SSH(Secure Shell)

를 24 (Telnet)

- 원격접속 MASA 특정 ASAP} 네트워크를통해다른컴퓨터에연결하여그컴퓨터에서제공하는서비스를받을수 UES 하는인터넷표준프로토콜을말함 . (1996 년개발됨 )

- 텔넷을이용하면네트워크에있는컴퓨터를자신의컴퓨터처럼파일생성 , 디렉토리생성등을자유롭게이용할수 US

- 일반적으로텔넷서비스를이용하기위해서는 AA 컴퓨터에서제공하는 AY 서버에 ABS 가지고있어야함 .

- Telnet 클라이언트는사용자의컴퓨터에실행되며 , AA 서버에접속하여커맨드를전송하고결과

## 기출 본문 (토픽 매칭)
_키워드 자동매칭 · 감리 법규는 2023+ 가중. 원본 PDF와 대조하세요._

### 기출 1. 2023년 100번
```
100. 다음 중 TCP/IP 모델의 트랜스포트 계층 프로토
콜에서 사용하는 포트 번호(Port Number)에 대
한 설명으로 가장 적절한 것은?
  ① 소스 포트 번호는 일반적으로 32비트를 사용한다.
  ② 포트 번호는 프로세스 간의 전달(process-to- 
process delivery)을 위해서 사용된다.
  ③ TCP에서 사용하는 포트 번호와 UDP에서 사용하
는 포트 번호는 중복될 수 없다.
  ④ 소스 포트 번호는 클라이언트 프로그램에서 주
로 사용하는 Well-known 포트 번호와 서버 프로
그램에서 주로 사용하는 동적 포트 번호 등이 
있다.
가. 컨테이너를 사용한 가상화의 경우 하이퍼바이저
를 사용하여 높은 입출력 성능을 보인다.
나. 컨테이너를 사용한 가상화의 경우 프로세스 수
준에서 가상화가 구현된다.
다. 컨테이너를 사용한 가상화의 경우 가상머신을 사
용하는 가상화 보다 자원 사용을 절감할 수 있다.
라. 컨테이너를 사용한 가상화의 경우 응용을 위한 
별도의 분리된 환경을 제공하므로 가상머신 
보다 높은 보안성을 갖는다.
( ㄱ )는 자연어 문장 생성에 특화된 모델로, 트랜
스포머의 디코더 부분만 따로 떼어서 학습 모형으
로 사용했다. 반면, ( ㄴ )는 트랜스포머의 인코드 
부분을 떼어서 사용했다. 따라서, ( ㄱ )가 단방향 
혹은 순방향으로의 셀프 어텐션만을 사용하는 것에 
반해, ( ㄴ )는 양방향 셀프 어텐션을 모두 활용할 
수 있다.


===== PAGE 20 =====

- 20 -
보  안
```

### 기출 2. 2021년 93번
```
93. OSI
계층에서 주요 계층별 대표 프로토콜을 짝지은 
 7
것으로 가장 올바른 것은?
계층데이터 링크
  
2
(
) : FDDI, PPP, SLIP, ATM
① 
계층네트워크
  
3
(
) : IP, ICMP, OSPF, DDP
② 
계층전송
  
4
(
) : TCP, UDP, ARP, MTP
③ 
  ④ 계층세션
5
(
) : Socket session, Named pipe, SPX, 
Net-Bios
```

### 기출 3. 2017년 93번
```
93. TCP/IP 계층모델에서 전송계층의 프로토콜이 아닌 
것은?
  ① TCP(Transmission Control Protocol)
  ② UDP(User Datagram Protocol) 
  ③ SCTP(Stream Control Transmission Protocol) 
  ④ 정답없음
```

### 기출 4. 2024년 97번
```
97. 다음 중 UDP 기반의 응용계층 프로토콜에 가장 
적합한 것은?
  ① telnet
  ② IMAP(Internet Message Access Protocol)
  ③ SMTP(Simple Mail Transfer Protocol)
  ④ SNMP(Simple Network Management Protocol)
```

### 기출 5. 2023년 77번
```
77. 다음 중 TCP와 UDP 프로토콜의 헤더 정보에 공통
적으로 존재하는 필드로 가장 적절한 것은?
  ① 체크섬(Checksum)
  ② 순서 번호(Sequence number)
  ③ 긴급 포인터(Urgent pointer) 
  ④ ACK 번호(Acknowledgment number)
```

### 기출 6. 2023년 91번
```
91. 다음 중 PPP(Point-to-Point Protocol)와 관련된 프
로토콜에 대한 설명으로 가장 적절하지 않은 것은?
 
  ① LCP(Link Control Protocol)는 링크를 설정하고 
구성하며 해제하기 위해 사용된다.
  ② NCP(Network Control Protocol)들은 네트워크 계
층 프로토콜을 설정하고 구성하기 위해 사용된다.
  ③ IPCP(Internet Protocol Control Protocol)는 
인터넷 프로토콜을 설정하고 구성하기 위한 
NCP(Network Control Protocol)이다.
  ④ CHAP(Challenge Handshake Authentication Protocol)
은 인증을 위해 사용하는 프로토콜로서 클라이
언트가 인증요청 패킷에서 사용자 이름과 비밀
번호를 보낸다.
```

## 변형 연습 (직접 작성)
- 숫자/주체/시점/옳고그름만 바꾼 유사문항 1개:
- 정답·근거:

## 오답 메모
- 오답사유(개념/함정/법규개정/계산):
- 다음 복습일:

로컬 파일: `notion/토픽콘텐츠/시스템구조/101_OSI·TCP_IP·프로토콜.md`