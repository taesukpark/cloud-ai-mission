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
## AI API 호출

서버 안에서 Google Gemini API를 한 번 호출하고 응답을 받았다.

### 환경변수 설정 (키 값은 기록하지 않음)

```console
ubuntu@ip-172-31-36-84:~$ read -rs GEMINI_API_KEY
ubuntu@ip-172-31-36-84:~$ export GEMINI_API_KEY
```

### 호출 코드 (`call_ai.py`)

키는 코드에 쓰지 않고 환경변수 `GEMINI_API_KEY`에서 읽는다.

```python
import json
import os
import urllib.error
import urllib.request

key = os.environ["GEMINI_API_KEY"]
url = ("https://generativelanguage.googleapis.com/v1beta/"
       "models/gemini-3.8-flash:generateContent")
prompt = "클라우드를 한 문장으로 설명해 줘."
body = {"contents": [{"parts": [{"text": prompt}]}]}

request = urllib.request.Request(
    url,
    data=json.dumps(body).encode("utf-8"),
    headers={
        "Content-Type": "application/json",
        "x-goog-api-key": key,
        "User-Agent": "mission3-1/1.0",
    },
)

print("요청:", json.dumps(body, ensure_ascii=False))
try:
    with urllib.request.urlopen(request, timeout=180) as response:
        print("상태 코드:", response.status)
        print(response.read().decode("utf-8"))
except urllib.error.HTTPError as error:
    print("상태 코드:", error.code)
    print(error.read().decode("utf-8"))
```

### 요청과 응답 원문

```console
ubuntu@ip-172-31-36-84:~$ python3 ~/call_ai.py
요청: {"contents": [{"parts": [{"text": "클라우드를 한 문장으로 설명해 줘."}]}]}
상태 코드: 200
{
  "candidates": [
    {
      "content": {
        "parts": [
          {
            "text": "**클라우드는 인터넷을 통해 데이터 저장, 프로그램 실행 등의 컴퓨팅 자원을 물리적 제약 없이 언제 어디서나 필요한 만큼 빌려 쓰는 기술입니다.**",
            "thoughtSignature": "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"
          }
        ],
        "role": "model"
      },
      "finishReason": "STOP",
      "index": 0
    }
  ],
  "usageMetadata": {
    "promptTokenCount": 12,
    "candidatesTokenCount": 34,
    "totalTokenCount": 642,
    "promptTokensDetails": [
      {
        "modality": "TEXT",
        "tokenCount": 12
      }
    ],
    "thoughtsTokenCount": 596,
    "serviceTier": "standard"
  },
  "modelVersion": "gemini-3.8-flash",
  "responseId": "txQ0a9K5NIyY0-kPi_fngAs"
}
```

| 항목 | 값 |
| --- | --- |
| 상태 코드 | 200 |
| 모델 이름 (`modelVersion`) | gemini-3.8-flash |
| 질문 토큰 (`promptTokenCount`) | 12 |
| 답변 토큰 (`candidatesTokenCount`) | 34 |
| 생각 토큰 (`thoughtsTokenCount`) | 596 |
| 전체 토큰 (`totalTokenCount`) | 642 |

### 남은 키 검사

키가 홈 폴더의 파일이나 명령 기록에 남았는지 검사했다.

```console
ubuntu@ip-172-31-36-84:~$ history -a
ubuntu@ip-172-31-36-84:~$ grep -rlF -- "${GEMINI_API_KEY:?}" ~ || echo "남은 키 없음"
남은 키 없음
```

### 키 관리 방법

- 이 방법을 고른 이유: (read -rs로 입력하면 키가 화면에 보이지 않고 명령 기록에도 남지 않는다. 코드에는 변수 이름만 있어서 GitHub에 올려도 키가 노출되지 않는다. 잠깐 쓰고 지울 서버라서, 접속을 끊으면 사라지는 방법이 알맞다고 생각했다.)
- 키가 저장될 수 있는 곳: (지금 방법에서는 서버의 메모리에만 있고, 접속을 끊으면 사라진다. 하지만 export 이름="키"로 입력하면 ~/.bash_history에, ~/.bashrc나 .env 파일에 적으면 디스크에 남는다. 코드에 직접 쓰면 GitHub의 이전 커밋에도 남는다. 내 컴퓨터에는 키를 적어 둔 메모장 파일이 있어서 과제가 끝나면 지울 것이다.)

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

## 보너스: 인스턴스를 껐다가 다시 켜기

디스크와 메모리에 각각 파일을 만들고, 중지 전과 다시 시작한 뒤의 상태를 비교했다.

### 중지 전

```console
ubuntu@ip-172-31-36-84:~$ echo "disk test" > ~/keep.txt
ubuntu@ip-172-31-36-84:~$ echo "memory test" > /dev/shm/gone.txt
ubuntu@ip-172-31-36-84:~$ cat ~/keep.txt; cat /dev/shm/gone.txt; echo "API 키: ${GEMINI_API_KEY:+설정됨}"; systemctl is-active nginx
disk test
memory test
API 키: 설정됨
active
```

### 다시 시작한 뒤

```console
ubuntu@ip-172-31-36-84:~$ cat ~/keep.txt; cat /dev/shm/gone.txt; echo "API 키: ${GEMINI_API_KEY:+설정됨}"; systemctl is-active nginx
disk test
cat: /dev/shm/gone.txt: No such file or directory
API 키:
active
```

### 비교표

| 대상 | 저장된 곳 | 중지 전 | 다시 시작한 뒤 | 결과 |
| --- | --- | --- | --- | --- |
| `keep.txt` | 디스크(EBS) | 있음 | 있음 | 남음 |
| `/dev/shm/gone.txt` | 메모리 | 있음 | 없음 | 사라짐 |
| 환경변수의 API 키 | 메모리 | 설정됨 | 비어 있음 | 사라짐 |
| Nginx | 디스크(EBS) | active | active | 남음 (자동으로 다시 켜짐) |
| 사설 IP | AWS의 자원 정보 | 172.31.36.84 | 172.31.36.84 | 남음 |
| 공인 IPv4 | AWS가 빌려준 주소 | 13.124.2.51 | 13.124.2.51 | 이번에는 같은 주소를 받음 (보장되지 않음) |

- 남는 것과 사라지는 것을 가르는 기준: [디스크(EBS)에 저장된 것은 남고, 메모리에만 있던 것은 사라졌다. keep.txt와 Nginx는 디스크에 있어서 남았고, gone.txt와 환경변수의 API 키는 메모리에 있어서 사라졌다. 공인 IP는 서버 안에 저장된 것이 아니라 AWS가 빌려주는 주소라서, 중지하면 반납되고 다시 켤 때 바뀔 수 있다. 이번에는 같은 주소를 다시 받았지만, 항상 같다고 믿으면 안 된다.]
- 서버를 오래 켜 두게 될 때 먼저 확인할 것: [가장 먼저 요금을 확인하겠다. 서버와 공인 IP는 켜 둔 시간만큼, 디스크는 서버를 중지해도 요금이 나오기 때문이다. 다음으로 SSH를 내 IP에만 열어 두었는지, 꺼졌다 켜져도 필요한 프로그램이 자동으로 켜지는지 확인하겠다. 이번 실습에서 Nginx는 자동으로 다시 켜졌지만 API 키는 사라졌다. 그래서 오래 켜 둘 서버라면 (내가 생각한 방법)도 미리 정해 두겠다.]
