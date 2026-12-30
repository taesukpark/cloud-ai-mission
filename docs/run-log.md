# 클라우드 인스턴스 및 AI API 실행 기록

- 실습 날짜: 2026-12-28 ~ 12-30 (계정 준비: 2026-12-26 ~ 12-27)
- 리전: 서울 (ap-northeast-2)
- 시각 표기: UTC (한국 시간은 UTC + 9시간)
- 계정 요금 플랜: 유료 (2026-12-30 확인)
- 예상 비용: 3시간 사용 시 (서버 0.013 + 공인 IPv4 0.005) × 3 = 약 0.054달러, 볼륨 요금은 별도
- 추가 과금 가능성: 유료 플랜이라 쓴 만큼 청구된다. 서버를 끄지 않거나 볼륨을 지우지 않으면 요금이 계속 나온다.
- 예산 알림: `mission3-1-budget`, 월 5달러, 이메일 알림 (설정 날짜: 2026-12-30)
- 가린 정보: 계정 번호, 내 공인 IP, 내 컴퓨터의 사용자 이름은 개인정보 보호를 위해 가렸다.

```console
~ $ echo $AWS_REGION
ap-northeast-2
~ $ aws freetier get-account-plan-state --region us-east-1 --no-cli-pager --query '[accountPlanType,accountPlanStatus]'
[
    "PAID",
    "ACTIVE"
]
```

`PAID`는 유료 플랜이라는 뜻이다. 요금 플랜은 us-east-1에서만 조회할 수 있어 이 조회 명령에만 그 리전을 썼고, 자원은 모두 서울 리전에서 만들었다.

## 1. 계정 준비와 IAM 사용자

### 루트 사용자 MFA 확인

계정 가입 시 인증 앱으로 MFA를 설정했고, 루트 사용자로 CloudShell에서 확인했다. (확인 날짜: 2026-12-29)

```console
$ aws iam get-account-summary --query 'SummaryMap.AccountMFAEnabled'
1
```

`1`은 루트 사용자의 MFA가 켜져 있다는 뜻이다.

### 실습용 IAM 사용자 확인

루트가 아닌 `mission-user`로 콘솔에 로그인하고 CloudShell에서 확인했다.

```console
$ aws sts get-caller-identity
{
    "UserId": "AIDAVX2P425WL5GR5RUGN",
    "Account": "숫자12자리",
    "Arn": "arn:aws:iam::숫자12자리:user/mission-user"
}
```

| 연결한 정책 | 할 수 있는 일 |
| --- | --- |
| AmazonEC2FullAccess | 서버, 키페어, 보안 그룹, 볼륨 관리 |
| AWSCloudShellFullAccess | 브라우저 안의 터미널 CloudShell 사용 |
| AWSCloudTrail_ReadOnlyAccess | 작업 기록 조회 |

- 이 정책만 연결한 이유: 실습에 필요한 서버 관리, CloudShell 사용, 작업 기록 조회 권한만 연결했다. 모든 권한을 줬다면 암호가 새어 나갔을 때 다른 사람이 새 관리자를 만들거나, 내가 실수로 관계없는 자원을 지울 수 있다. 이 정책으로도 비싼 서버를 켤 수는 있어 위험이 아주 없지는 않지만, 권한을 줄이면 사고가 나도 피해가 작아진다. 실제로 `mission-user`로는 요금 화면을 볼 수 없어서, 요금은 루트로 따로 확인했다.

## 2. 인스턴스 생성과 키 접속

| 항목 | 값 |
| --- | --- |
| 인스턴스 ID | i-0728fb6b829299b75 |
| 인스턴스 유형 | t3.micro |
| 운영체제 | Ubuntu 26.04.1 LTS |
| 인스턴스 생성 시각 | 2026-12-29T19:01:59+00:00 |
| 공인 IPv4 주소 | 13.124.2.51 |
| 사설 IP 주소 | 172.31.36.84 |
| EBS 볼륨 ID | vol-01c1cbbaed44c929c (8GiB) |
| 보안 그룹 ID / 이름 | sg-0444b0f6af13e65ce / mission3-1-web |
| 키페어 ID / 이름 | key-05a91cdbc1913de2a / mission3-1-key |
| 키페어 생성 시각 | 2026-12-29T18:49:40+00:00 |
| 키 파일 보관 위치 | 내 컴퓨터 사용자 폴더의 `.ssh` (저장소에 넣지 않음, 실습 후 삭제) |

처음 만든 인스턴스는 키 파일을 찾지 못해 종료하고 새로 만들었다. 이 문서의 값은 모두 새 인스턴스의 것이다. 자세한 내용은 [troubleshooting.md](troubleshooting.md)에 적었다.

### 운영체제와 웹 서버를 고른 이유

| 선택 | 고른 이유 | 이후 실행한 명령에 준 영향 | 다른 것을 골랐다면 |
| --- | --- | --- | --- |
| Ubuntu 26.04.1 LTS | Python 3.10 이상이 기본으로 들어 있어 AI API 코드를 바로 실행할 수 있다 (실제 버전 3.14.4) | 접속 계정이 `ubuntu`이고, 프로그램을 `apt`로 설치했다 | Amazon Linux 2023이면 접속 계정은 `ec2-user`, 설치 명령은 `dnf`이다 |
| Nginx | `apt`로 바로 설치할 수 있고, 페이지 하나를 보여 주는 데 충분하다 | 서비스 이름 `nginx`로 켜고 확인했고, 응답의 `Server` 줄에 `nginx/1.28.3 (Ubuntu)`가 나왔다 | Apache이면 Ubuntu에서 패키지와 서비스 이름이 `apache2`이고, `Server` 줄도 `Apache`로 나온다 |

### 직접 만든 것과 함께 생긴 것

내가 명령이나 버튼으로 만들려고 한 것은 **직접 생성**, 그 조작 때문에 저절로 함께 생긴 것은 **부수 생성**으로 구분했다.

| 산출물 | 구분 | 어떤 조작의 결과인가 | 근거 |
| --- | --- | --- | --- |
| 키페어 `mission3-1-key` | 직접 | 키 페어 생성 | 생성 시각이 인스턴스보다 빠름 (18:49:40) |
| 키 파일 `mission3-1-key.pem` | 부수 | 키 페어 생성 → 자동으로 내려받아짐 | 내 컴퓨터의 `.ssh`에 보관 |
| 보안 그룹 `mission3-1-web` | 직접 | 첫 인스턴스를 만들 때 이름과 22번 규칙을 지정해 생성 | 새 인스턴스에서는 기존 것을 선택해 다시 사용 |
| EC2 인스턴스 | 직접 | 인스턴스 시작 | CloudTrail의 `RunInstances` (19:01:59) |
| EBS 볼륨 8GiB | 부수 | 인스턴스 시작 → 운영체제를 담을 디스크가 함께 생성됨 | 인스턴스보다 1초 뒤에 생성됨 (19:02:00) |
| 공인 IPv4 주소 | 부수 | 인스턴스 시작 → 퍼블릭 IP 자동 할당 | 따로 만든 적이 없음 |
| 사설 IP 주소 | 부수 | 인스턴스 시작 → AWS가 자동으로 지정 | 따로 만든 적이 없음 |
| Nginx | 직접 | `sudo apt install -y nginx` | 3번 웹 서버 응답 확인 |
| `nginx-common` | 부수 | Nginx 설치 → 필요한 프로그램이 함께 설치됨 | 설치 출력의 `Installing dependencies` |
| `index.html` | 직접 | `echo ... \| sudo tee ...` | 3번 웹 서버 응답 확인 |
| `call_ai.py`, 환경변수의 API 키 | 직접 | 파일 작성, `read`와 `export` | 4번 AI API 호출 |
| AI API 응답 | 직접 | `python3 ~/call_ai.py` | 상태 코드 200 |
| CloudTrail 이벤트 기록 | 부수 | 인스턴스를 만들고 지우는 조작 → AWS가 자동으로 기록 | [cleanup-checklist.md](cleanup-checklist.md) 4번 |

직접 만든 것만 기억하면 볼륨과 공인 IP처럼 함께 생긴 자원을 빠뜨리기 쉽다. 두 자원은 요금이 나오므로 정리할 때 따로 확인했다.

### 자원 조회

```console
~ $ aws ec2 describe-instances --no-cli-pager --region ap-northeast-2 --output table --query Reservations[].Instances[].[InstanceId,State.Name,LaunchTime,PublicIpAddress,PrivateIpAddress]
------------------------------------------------------------------------------------------------
|                                       DescribeInstances                                      |
+---------------------+----------+-----------------------------+--------------+----------------+
|  i-0728fb6b829299b75|  running |  2026-12-29T19:01:59+00:00  |  13.124.2.51 |  172.31.36.84  |
+---------------------+----------+-----------------------------+--------------+----------------+
~ $ aws ec2 describe-volumes --no-cli-pager --region ap-northeast-2 --output table --query Volumes[].[VolumeId,CreateTime,Size,State]
------------------------------------------------------------------------------
|                               DescribeVolumes                              |
+------------------------+------------------------------------+----+---------+
|  vol-01c1cbbaed44c929c |  2026-12-29T19:02:00.031000+00:00  |  8 |  in-use |
+------------------------+------------------------------------+----+---------+
~ $ aws ec2 describe-key-pairs --no-cli-pager --region ap-northeast-2 --output table --query KeyPairs[].[KeyPairId,KeyName,CreateTime]
---------------------------------------------------------------------------------
|                               DescribeKeyPairs                                |
+------------------------+-----------------+------------------------------------+
|  key-05a91cdbc1913de2a |  mission3-1-key |  2026-12-29T18:49:40.054000+00:00  |
+------------------------+-----------------+------------------------------------+
```

### 보안 그룹의 SSH 22/tcp 허용 출처

```console
~ $ aws ec2 describe-security-groups --no-cli-pager --region ap-northeast-2 --output json --group-names mission3-1-web --query SecurityGroups[].[GroupId,GroupName,IpPermissions]
[
    [
        "sg-0444b0f6af13e65ce",
        "mission3-1-web",
        [
            {
                "IpProtocol": "tcp",
                "FromPort": 22,
                "ToPort": 22,
                "UserIdGroupPairs": [],
                "IpRanges": [
                    {
                        "CidrIp": "xxx.xx.xxx.xxx/32"
                    }
                ],
                "Ipv6Ranges": [],
                "PrefixListIds": []
            }
        ]
    ]
]
```

22번 포트는 내 공인 IP 하나(`/32`)에서만 접속할 수 있다.

### 접속 전 키 파일 권한

```console
PS C:\Users\사용자명> $key = "$HOME\.ssh\mission3-1-key.pem"
PS C:\Users\사용자명> icacls $key /inheritance:r
처리된 파일: C:\Users\사용자명\.ssh\mission3-1-key.pem
1 파일을 처리했으며 0 파일은 처리하지 못했습니다.
PS C:\Users\사용자명> icacls $key /grant:r "$(whoami):(R)"
처리된 파일: C:\Users\사용자명\.ssh\mission3-1-key.pem
1 파일을 처리했으며 0 파일은 처리하지 못했습니다.
PS C:\Users\사용자명> icacls $key /remove "*S-1-5-18" "*S-1-5-32-544"
처리된 파일: C:\Users\사용자명\.ssh\mission3-1-key.pem
1 파일을 처리했으며 0 파일은 처리하지 못했습니다.
PS C:\Users\사용자명> icacls $key
C:\Users\사용자명\.ssh\mission3-1-key.pem [컴퓨터]\사용자명:(R)

1 파일을 처리했으며 0 파일은 처리하지 못했습니다.
```

나에게만 읽기 권한 `(R)`이 있다.

### 키 파일을 잃어버리면 생기는 일

- 둔 곳: 프라이빗 키는 내 컴퓨터 사용자 폴더의 `.ssh`에만 두고, 나만 읽을 수 있게 했다. 서버에는 짝이 되는 퍼블릭 키만 있다.
- 다시 받을 수 있는가: 프라이빗 키는 만들 때 한 번만 내려받을 수 있다. AWS가 보관하지 않으므로 잃어버리면 다시 받을 수 없다.
- 인스턴스에 생기는 일: 서버와 웹 서버는 멈추지 않고 요금도 계속 나온다. 하지만 그 키로는 다시 SSH 접속을 할 수 없다. 서버를 중지한 뒤 새 퍼블릭 키를 넣는 등의 복구 절차를 거치거나, 이번처럼 서버를 새로 만들어야 한다.
- 남이 가져가면: 그 사람이 서버에 접속할 수 있다. 22번 포트를 내 IP로 제한해 두면 키만으로는 들어올 수 없어 위험이 줄어든다.
- 이번 실습에서는 키 파일을 찾지 못해 첫 인스턴스를 종료하고 새로 만들었다. ([troubleshooting.md](troubleshooting.md) 5번)

### SSH 접속 후 명령어 실행

```console
PS C:\Users\사용자명> ssh -i $HOME\.ssh\mission3-1-key.pem ubuntu@13.124.2.51
Welcome to Ubuntu 26.04.1 LTS (GNU/Linux 7.0.0-1021-aws x86_64)
(접속 안내문 생략)
Last login: Tue Dec 29 19:13:36 2026 from xxx.xx.xxx.xxx
```

아래는 같은 서버에서 보너스 과제를 마친 뒤 실행한 결과이다.

```console
ubuntu@ip-172-31-36-84:~$ whoami; hostname; python3 --version
ubuntu
ip-172-31-36-84
Python 3.14.4
```

`whoami`가 `ubuntu`이고 `hostname`이 서버 이름이므로, 내 컴퓨터가 아닌 서버에서 실행되었다.

## 3. 웹 서버 응답 확인

실행 명령어:

```console
ubuntu@ip-172-31-36-84:~$ sudo apt update
(목록 다운로드 출력 생략)
Fetched 32.8 MB in 4s (8036 kB/s)
ubuntu@ip-172-31-36-84:~$ sudo apt install -y nginx
Installing:
  nginx

Installing dependencies:
  nginx-common
(나머지 설치 출력 생략)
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

- 상태줄: `HTTP/1.1 200 OK`
- Server 줄: `Server: nginx/1.28.3 (Ubuntu)`
- 서버 안에서 확인한 이유: 이번에는 웹 서버가 응답하는지만 확인하면 되었다. `localhost`로 요청하면 보안 그룹을 거치지 않으므로 80번 포트를 밖에 열지 않아도 된다. 외부에서는 접속할 수 없어 공격받을 곳도 줄어든다.

### 200 응답이 확인해 준 것과 확인해 주지 못한 것

| 확인된 것 | 확인되지 않은 것 |
| --- | --- |
| Nginx가 실행 중이고 80번 포트에서 요청을 받는다 | 인터넷에서 이 페이지에 접속할 수 있는지 |
| 요청한 페이지를 찾아 정상으로 돌려주었다 | 보안 그룹이 80번 포트를 허용하는지 |
| 본문이 내가 만든 `<h1>mission3-1</h1>`이다 | AI API가 동작하는지, 접속이 많아도 버티는지 |

`localhost` 요청은 서버 안에서 끝나 보안 그룹을 지나지 않는다. 그래서 200은 웹 서버가 정상이라는 뜻일 뿐, 외부에서 접속된다는 뜻은 아니다. 이번에는 80번 포트를 열지 않았으므로 외부에서 접속되지 않는 것이 의도한 설정이다.

## 4. AI API 호출과 키 관리

### 서비스와 데이터 사용 정책

- 서비스: Google Gemini API (Google AI Studio에서 2026-12-30 발급)
- 결제 수단 등록: 안 함
- 요금 등급: Free
- 데이터 사용 정책: 무료 등급에서 입력한 내용은 Google 제품 개선에 쓰인다. (확인 날짜: 2026-12-30)
- 나의 판단: 무료 등급에서 보낸 질문은 다른 사람이 볼 수도 있으므로, 보안 정보나 개인정보가 포함된 질문은 입력하지 않기로 했다.
- 확인한 곳: https://aistudio.google.com/docs/pricing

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

환경변수의 키는 서버 접속을 끊으면서 사라졌고, 다시 시작한 뒤에도 비어 있음을 5번 보너스에서 확인했다. 인스턴스를 종료하면서 서버의 파일도 모두 삭제되었다.

### 키 관리 방법

- 이 방법을 고른 이유: read -rs로 입력하면 키가 화면에 보이지 않고 명령 기록에도 남지 않는다. 코드에는 변수 이름만 있어서 GitHub에 올려도 키가 노출되지 않는다. 잠깐 쓰고 지울 서버라서, 접속을 끊으면 사라지는 방법이 알맞다고 생각했다.
- 키가 저장될 수 있는 곳: 지금 방법에서는 서버의 메모리에만 있고, 접속을 끊으면 사라진다. 하지만 export 이름="키"로 입력하면 ~/.bash_history에, ~/.bashrc나 .env 파일에 적으면 디스크에 남는다. 코드에 직접 쓰면 GitHub의 이전 커밋에도 남는다. 내 컴퓨터에는 키를 적어 둔 메모장 파일이 있어서 과제가 끝나면 지울 것이다.

### 키를 코드에 두었다면 유출되는 경로

1. 코드에 키를 직접 적는다.
2. `git add`와 `commit`을 하면 키가 커밋 기록에 저장된다.
3. `push`하면 GitHub에 올라가고, 공개 저장소이면 누구나 볼 수 있다.
4. 나중에 코드에서 지워도 이전 커밋에 남아 있고, 이미 복사되었을 수도 있다.
5. 다른 사람이 그 키로 API를 호출하면 내 사용 한도가 줄고, 유료라면 요금이 나온다.

이미 올렸다면 지우는 것으로는 부족하고, 키를 폐기한 뒤 새로 발급받아야 한다. 이번 코드에는 `os.environ["GEMINI_API_KEY"]`라는 변수 이름만 있다.

## 5. 보너스: 껐다가 다시 켠 뒤 비교

디스크와 메모리에 각각 파일을 만들고, 중지 전과 다시 시작한 뒤의 상태를 비교했다.

### 중지 전

```console
ubuntu@ip-172-31-36-84:~$ cat ~/keep.txt; cat /dev/shm/gone.txt; echo "API 키: ${GEMINI_API_KEY:+설정됨}"; systemctl is-active nginx
disk test
memory test
API 키: 설정됨
active
```

### 중지된 상태

```console
~ $ aws ec2 describe-instances --no-cli-pager --region ap-northeast-2 --output table --query Reservations[].Instances[].[InstanceId,State.Name,LaunchTime,PublicIpAddress,PrivateIpAddress]
-----------------------------------------------------------------------------------------
|                                   DescribeInstances                                   |
+----------------------+----------+-----------------------------+-------+---------------+
|  i-0728fb6b829299b75 |  stopped |  2026-12-29T19:01:59+00:00  |  None |  172.31.36.84 |
+----------------------+----------+-----------------------------+-------+---------------+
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
| 인스턴스 ID | AWS의 자원 정보 | i-0728fb6b829299b75 | 같음 | 남음 |
| 사설 IP | AWS의 자원 정보 | 172.31.36.84 | 172.31.36.84 | 남음 |
| 공인 IPv4 | AWS가 빌려준 주소 | 13.124.2.51 | 새 주소 ([체크리스트](cleanup-checklist.md)에 기록) | 바뀜 |
| `LaunchTime` | 인스턴스 정보 | 2026-12-29T19:01:59 | 2026-12-29T21:21:59 | 바뀜 |

### 조작별 직접 결과와 부수 결과

| 조작 | 직접 결과 | 부수 결과 |
| --- | --- | --- |
| 인스턴스 중지 | 상태가 `stopped`로 바뀜 | 메모리의 값이 사라지고, 공인 IPv4가 반납됨 (`None`) |
| 인스턴스 시작 | 상태가 `running`으로 바뀜 | 새 공인 IPv4를 받고, `LaunchTime`이 바뀌고, Nginx가 자동으로 켜짐 |

Nginx가 자동으로 켜진 것은 앞에서 `systemctl enable`로 자동 실행을 등록해 두었기 때문이다.

### 정리

- 남는 것과 사라지는 것을 가르는 기준: 디스크(EBS)에 저장된 것은 남고, 메모리에만 있던 것은 사라졌다. keep.txt와 Nginx는 디스크에 있어서 남았고, gone.txt와 환경변수의 API 키는 메모리에 있어서 사라졌다. 공인 IP는 서버 안에 저장된 것이 아니라 AWS가 빌려주는 주소라서, 중지하면 반납되고 다시 켤 때 바뀔 수 있다. 이번에도 중지했다가 시작하니 다른 주소로 바뀌었다.
- 서버를 오래 켜 두게 될 때 먼저 확인할 것: 가장 먼저 요금을 확인하겠다. 서버와 공인 IP는 켜 둔 시간만큼, 디스크는 서버를 중지해도 요금이 나오기 때문이다. 다음으로 SSH를 내 IP에만 열어 두었는지, 꺼졌다 켜져도 필요한 프로그램이 자동으로 켜지는지 확인하겠다. 이번 실습에서 Nginx는 자동으로 다시 켜졌지만 API 키는 사라졌다. 그래서 오래 켜 둘 서버라면 AWS Secrets Manager 같은 보관 서비스에서 키를 가져오는 방법도 미리 정해 두겠다.
