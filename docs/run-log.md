# 클라우드 인스턴스 및 AI API 실행 기록

- 실습 날짜: [2026-12-28 ~ 12-30 (계정 준비: 2026-12-26 ~ 12-27)]
- 리전: 서울 (ap-northeast-2)

```
~ $ echo $AWS_REGION
ap-northeast-2
```
<img width="790" height="320" alt="image" src="https://github.com/user-attachments/assets/6350feed-cd11-4d70-88d4-e7317d12eb7c" />


- 계정 요금 플랜: [무료 / 유료]
- 예상 비용: 3시간 사용 시 약 0.054달러 + 볼륨 요금
- 예산 알림: `mission3-1-budget`, 월 5달러, 이메일 알림 (설정 날짜: 2026-12-30)

## AI API 준비
```
- 서비스: Google Gemini API
- 발급한 곳: Google AI Studio
- 키 이름: mission3-1
- 발급 날짜: 2026-12-30
- 결제 수단 등록: 안 함
- 키 보관: 비밀번호 개인적으로 기록해 둠
- 요금 등급: Free (무료, 결제 수단 등록 안 함)
- 데이터 사용 정책: 무료 등급에서 입력한 내용은 Google 제품 개선에 쓰인다. (확인 날짜: 2026-12-30)
- 나의 판단: (무료 등급에서 보낸 질문은 다른 사람이 볼 수도 있으므로, 보안 정보나 개인정보가 포함된 질문은 입력하지 않기로 했습니다.)
- 확인한 곳: (https://aistudio.google.com/docs/pricing)
```
- 시각 표기: [UTC / KSTUTC (한국 시간은 UTC + 9시간)]
```
~ $ date -u
Tue Dec 29 04:48:17 PM UTC 2026
```

## 루트 사용자 MFA 확인

계정 가입 시 인증 앱으로 MFA를 설정했고, 루트 사용자로 CloudShell에서 확인했다. (확인 날짜: 2026-12-29)

```
$ aws iam get-account-summary --query 'SummaryMap.AccountMFAEnabled'
1
```

`1`은 루트 사용자의 MFA가 켜져 있다는 뜻이다.
(참고 : 0: 이 계정에는 아직 없습니다.)
```
MFA 확인앱은 Google Authenticator 무료앱입니다. Google OTP라는 이름으로 보일 수 있습니다.
휴대폰에서 Authenticator나 OTP로 검색해 보세요. 
앱을 열었을 때 Amazon Web Services 또는 AWS 계정이 적힌 항목과 30초마다 바뀌는 6자리 숫자가 다중인증 번호입니다.
```

## 1. 실습용 IAM 사용자 접근

- 계정 번호: 숫자12자
- IAM 사용자 이름: [mission-user]
- 사용자 ARN: arn:aws:iam::숫자12자:user/mission-user
- 연결한 정책: AmazonEC2FullAccess, AWSCloudShellFullAccess, AWSCloudTrail_ReadOnlyAccess
- 이 정책만 연결한 이유
| 정책 | 할 수 있는 일 |
| --- | --- |
| AmazonEC2FullAccess | 서버, 키페어, 보안 그룹, 볼륨 관리 |
| AWSCloudShellFullAccess | CloudShell 사용 |
| AWSCloudTrail_ReadOnlyAccess | 작업 기록 조회 |

```console
$ aws sts get-caller-identity
[{
    "UserId": "AIDAVX2P425WL5GR5RUGN",
    "Account": "숫자12자리",
    "Arn": "arn:aws:iam::숫자12자리:user/mission-user"
}]
```

## 2. 인스턴스 생성과 키 접속

| 항목 | 값 |
| --- | --- |
| 인스턴스 ID | [i-...] |
| 인스턴스 유형 | t3.micro |
| 운영체제 | [채우기] |
| 인스턴스 생성 시각 | [채우기] |
| 공인 IPv4 주소 | [처음 받은 주소] |
| EBS 볼륨 ID | [vol-...] |
| 보안 그룹 ID / 이름 | [sg-... / 이름] |
| 키페어 ID / 이름 | [key-... / 이름] |
| 키페어 생성 시각 | [채우기] |
| 키 파일 보관 위치 | [경로만. 파일은 저장소에 넣지 않음] |

## 인스턴스 정보

서울 리전에 EC2 인스턴스 1대를 만들고 CloudShell에서 조회했다. 시각은 UTC이다.

```
(명령과 출력 표 전체를 붙여 넣기)
```

- 인스턴스 ID: i-...
- 생성 시각(UTC): (Launch 값)
- 공인 IPv4: (PublicIP 값)
- 사설 IP: (PrivateIP 값)
- 유형과 운영체제: t3.micro, Ubuntu Server LTS
- 볼륨: 8GiB

### 접속 전 키 파일 권한

```console
[
1) 파일 위치 정하기
PS C:\Users\사용자ID> $key = "$HOME\.ssh\mission3-1-key.pem"
2) 상위 폴더에서 물려받은 권한 없애기
PS C:\Users\사용자ID> icacls $key /inheritance:r
처리된 파일: C:\Users\사용자ID\.ssh\mission3-1-key.pem
1 파일을 처리했으며 0 파일은 처리하지 못했습니다.
3) 나에게 읽기 권한만 주기
PS C:\Users\사용자ID> icacls $key /grant:r "$(whoami):(R)"
처리된 파일: C:\Users\사용자ID\.ssh\mission3-1-key.pem
1 파일을 처리했으며 0 파일은 처리하지 못했습니다.
4) 나머지 둘 제거하기
PS C:\Users\사용자ID> icacls $key /remove "*S-1-5-18" "*S-1-5-32-544"
처리된 파일: C:\Users\사용자ID\.ssh\mission3-1-key.pem
1 파일을 처리했으며 0 파일은 처리하지 못했습니다.
5) 확인하기
PS C:\Users\사용자ID> icacls $key
C:\Users\사용자ID\.ssh\mission3-1-key.pem 소속\사용자ID:(R)

1 파일을 처리했으며 0 파일은 처리하지 못했습니다.
]
```

### 보안 그룹의 SSH 22/tcp 허용 출처

```console
[describe-security-groups 명령과 출력 원문 붙여넣기]
```

### 인스턴스 정보

```console
[describe-instances 명령과 출력 원문 붙여넣기]
```

### SSH 접속 후 명령어 실행

```console
## SSH 접속 확인

키 파일의 권한을 나만 읽을 수 있게 제한한 뒤, 내 컴퓨터의 PowerShell에서 접속했다.

```
PS C:\Users\사용자명> ssh -i $HOME\.ssh\mission3-1-key.pem ubuntu@공인IP
```

서버 안에서 실행한 결과:

```
ubuntu@ip-172-31-...:~$ whoami
ubuntu
ubuntu@ip-172-31-...:~$ hostname
ip-172-31-...
ubuntu@ip-172-31-...:~$ python3 --version
Python 3...


PS C:\Users\사용자명> ssh -i $HOME\.ssh\mission3-1-key.pem ubuntu@공인IP
Welcome to Ubuntu 26.04.1 LTS (GNU/Linux 7.0.0-1021-aws x86_64)

 * Documentation:  https://docs.ubuntu.com
 * Management:     https://landscape.canonical.com
 * Support:        https://ubuntu.com/pro

 System information as of Tue Dec 29 19:27:41 UTC 2026

  System load:  0.0               Temperature:           -273.1 C
  Usage of /:   30.2% of 6.61GB   Processes:             117
  Memory usage: 25%               Users logged in:       0
  Swap usage:   0%                IPv4 address for ens5: 172.31.36.84(서버의 사설IP)


Expanded Security Maintenance for Applications is not enabled.

0 updates can be applied immediately.

Enable ESM Apps to receive additional future security updates.
See https://ubuntu.com/esm or run: sudo pro status


Last login: Tue Dec 29 19:13:36 2026 from xxx.xx.xxx.xxx(내 컴퓨터의 공인 IP와 사용자 이름은 개인정보 보호를 위해 가렸다.)
```

- 접속 계정: ubuntu (Ubuntu 이미지의 기본 계정)
- 확인한 것: `whoami`가 `ubuntu`이고 `hostname`이 서버 이름이므로, 내 컴퓨터가 아닌 서버에서 실행되었다.
[ssh 명령, whoami, hostname, cat /etc/os-release 등의 출력 원문 붙여넣기]
```

## 3. 웹 서버 응답 확인

실행 명령어:

```console
ubuntu@ip-172-31-36-84:~$ sudo apt update
(목록 다운로드 출력 생략)
Fetched 32.8 MB in 4s (8036 kB/s)
ubuntu@ip-172-31-36-84:~$ sudo apt install -y nginx
(설치 출력 생략)
Setting up nginx (1.28.3-2ubuntu1.16) ...
ubuntu@ip-172-31-36-84:~$ sudo systemctl enable --now nginx
Synchronizing state of nginx.service with SysV service script with /usr/lib/systemd/systemd-sysv-install.
Executing: /usr/lib/systemd/systemd-sysv-install enable nginx
ubuntu@ip-172-31-36-84:~$ echo '<h1>mission3-1</h1>' | sudo tee /var/www/html/index.html
<h1>mission3-1</h1>
```

HTTP 응답 (상태줄과 Server 줄 포함):

```console
ubuntu@ip-172-31-36-84:~$ curl -s -i http://localhost/
HTTP/1.1 200 OK
Server: nginx/1.28.3 (Ubuntu)
Date: Tue, 29 Dec 2026 19:52:28 GMT
Content-Type: text/html
Content-Length: 20
Last-Modified: Tue, 29 Dec 2026 19:51:47 GMT
Connection: keep-alive
ETag: "6b340f53-14"
Accept-Ranges: bytes

<h1>mission3-1</h1>
```

- 서버 안에서 확인한 이유:


## 웹 서버 응답 확인

Nginx를 설치하고 페이지를 만든 뒤, 서버 안에서 HTTP 200 응답을 확인했다.

실행한 명령:

```bash
sudo apt update
sudo apt install -y nginx
sudo systemctl enable --now nginx
echo '<h1>mission3-1</h1>' | sudo tee /var/www/html/index.html
```

응답 확인:

```
ubuntu@ip-172-31-...:~$ curl -s -i http://localhost/
(실제 출력 전체를 붙여 넣기)
```

- 상태줄: `HTTP/1.1 200 OK`
- Server 줄: `Server: nginx/...`
- 서버 안에서 확인한 이유: (본인의 말로 한 문장)
- 서버 안에서 확인한 이유는 이 질문에 답하면 됩니다. "80번 포트를 밖에 열지 않고도 확인할 수 있는 방법은 무엇이었나?"
```

## 4. AI API 호출과 키 관리

- 사용한 서비스와 모델: [채우기]
- 데이터 사용 정책에서 확인한 내용: [직접 확인한 내용과 확인 날짜]

### 환경변수 설정 (키 값 제외)

```console
[환경변수 설정 명령과 확인 출력 붙여넣기. 키 값이 없는지 다시 볼 것]
```

- 이 방법을 고른 이유: [자신의 말로]
- 키 값이 저장될 수 있는 곳: [자신의 말로]

### 요청과 응답 원문

```console
[python3 call_ai.py 출력 원문 붙여넣기]
```

- 응답의 모델 이름과 사용량: [채우기]

### 실습 후 남은 키 확인과 제거

```console
[검사 명령과 출력, unset 결과 붙여넣기]
```

## 5. 보너스: 껐다가 다시 켠 뒤 비교

<!-- 보너스를 하지 않으면 이 절을 지운다. 새 공인 IPv4 주소는 여기 적지 않고 체크리스트에만 적는다. -->

| 항목 | 끄기 전 | 다시 켠 뒤 | 결과 |
| --- | --- | --- | --- |
| 인스턴스 ID | [값] | [값] | [남음 / 사라짐 / 바뀜] |
| 사설 IPv4 주소 | [값] | [값] | [ ] |
| 공인 IPv4 주소 | [처음 주소] | 체크리스트에 기록 | [ ] |
| EBS 볼륨 ID | [값] | [값] | [ ] |
| 홈 디렉터리 파일 | [값] | [값] | [ ] |
| 메모리(/dev/shm) 파일 | [값] | [값] | [ ] |
| 환경변수 GEMINI_API_KEY | [설정됨 / 없음] | [설정됨 / 없음] | [ ] |
| 웹 서버 상태 | [값] | [값] | [ ] |
| 부팅 ID | [값] | [값] | [ ] |

- 남는 것과 사라지는 것을 가르는 기준: [자신의 말로]
- 서버를 오래 켜 두게 될 때 먼저 확인할 것: [자신의 말로]
