# 미션 3-1: 클라우드에 내 작업 공간 만들고 AI 붙여 보기

```
클라우드는 클라우드 컴퓨팅을 줄여 표현한 것이며, 서버, 저장 공간, 데이터베이스 같은 IT 자원뿐만 아니라 플랫폼, 애플리케이션까지
직접 사지 않고 인터넷으로 필요한 만큼 빌려 쓰고, 쓴 만큼 요금을 내는 방식입니다. 
즉 Data 저장과 접근을 인터넷으로 언제 어디서든 접근 가능한 가상화 기술입니다.
```
```
리전: 서버와 데이터를 둘 지역입니다. 이번 미션은 서울(ap-northeast-2)입니다.
가용 영역: 전원과 냉각이 분리되어 있어 한 곳에 문제가 생겨도 다른 곳이 버팁니다. 
    리전마다 최소 3개가 있고, 서울에는 4개(ap-northeast-2a~2d)가 있습니다. EC2 인스턴스는 이 중 한 곳에 만들어집니다.
엣지 로케이션: 사용자 가까이에 콘텐츠 복사본을 두고 빠르게 전달합니다. CloudFront 같은 서비스가 쓰며, 이번 미션에서는
    사용하지 않습니다.
```

AWS 서울 리전(`ap-northeast-2`)에서 EC2 한 대를 만들고, 웹 서버 응답과 AI API 호출을 확인한 뒤 정리하는 실습 저장소입니다. 
실행 기록은 `docs` 폴더에 있고, 이 문서에는 실습 절차, 확인 문제의 답, 직접 실행한 과정을 기록하였습니다.

## 저장소 구성

| 문서 | 내용 |
| --- | --- |
| [docs/run-log.md](docs/run-log.md) | 인스턴스와 AI API 실행 기록 |
| [docs/cleanup-checklist.md](docs/cleanup-checklist.md) | 자원 점검과 정리 체크리스트 |
| [docs/troubleshooting.md](docs/troubleshooting.md) | 오류와 조치 기록 |
| [scripts/call_ai.py](scripts/call_ai.py) | AI API 호출 코드 (키는 환경변수에서 읽음) |

## 목차

- [실습 결과](#실습-결과)
- [평가 항목별 근거](#평가-항목별-근거)
- [보고서 구성](#보고서-구성)
- [미션 한눈에 보기](#미션-한눈에-보기)
- [1단계: AWS CLI 설치 (선택)](#1단계-aws-cli-설치-선택)
- [2단계: AWS 계정과 AI API 키 준비](#2단계-aws-계정과-ai-api-키-준비)
- [3단계: 실습용 IAM 사용자 만들기](#3단계-실습용-iam-사용자-만들기)
- [4단계: 인스턴스 만들고 SSH 접속하기](#4단계-인스턴스-만들고-ssh-접속하기)
- [5단계: 웹 서버 켜고 응답 확인하기](#5단계-웹-서버-켜고-응답-확인하기)
- [6단계: AI API 호출하고 키 관리하기](#6단계-ai-api-호출하고-키-관리하기)
- [7단계: 껐다가 다시 켜기 (보너스, 선택)](#7단계-껐다가-다시-켜기-보너스-선택)
- [8단계: 자원 정리하고 비용 확인하기](#8단계-자원-정리하고-비용-확인하기)
- [9단계: 점검하고 제출하기](#9단계-점검하고-제출하기)
- [부록 A. 오류 사전](#부록-a-오류-사전)
- [부록 B. 용어 정리](#부록-b-용어-정리)
- [부록 C. 미션을 통해 학습한 내용 정리](#부록-c-미션을-통해-학습한-내용-정리)

## 실습 결과

| 단계 | 결과 |
| --- | --- |
| 계정 준비 | 루트 MFA 설정, 유료 플랜 확인, 월 5달러 예산 알림 |
| IAM 사용자 | `mission-user`에 정책 3개만 연결 |
| 서버 | 서울 리전, `t3.micro`, Ubuntu 26.04.1 LTS |
| SSH | 22번 포트를 내 IP 하나(`/32`)에만 허용하고 접속 |
| 웹 서버 | Nginx, 서버 안에서 `HTTP/1.1 200 OK` 확인 |
| AI API | Gemini(`gemini-3.8-flash`), 상태 코드 200 |
| 보너스 | 중지 후 다시 시작: 디스크의 파일은 남고 메모리의 값은 사라짐 |
| 정리 | 인스턴스 종료, 볼륨과 키페어 0개, 생성과 종료 이벤트 확인 |

## 평가 항목별 근거

평가에서 확인하는 내용이 어느 문서에 있는지 정리했습니다. 링크를 누르면 해당 위치로 이동합니다.

| 번호 | 확인할 내용 | 근거 위치 |
| --- | --- | --- |
| 1 | 목록에 넣은 자원과 넣지 않은 자원, 그 기준 | [목록에 넣은 기준](docs/cleanup-checklist.md#목록에-넣은-기준) |
| 2 | 각 자원이 어느 조작에서 생겼는지, 직접 만든 것과 함께 생긴 것 | [직접 만든 것과 함께 생긴 것](docs/run-log.md#직접-만든-것과-함께-생긴-것) |
| 3 | 운영체제와 웹 서버를 고른 이유와 이후 명령에 준 영향 | [운영체제와 웹 서버를 고른 이유](docs/run-log.md#운영체제와-웹-서버를-고른-이유) |
| 4 | 루트가 아닌 IAM 사용자로 작업한 근거와 이유 | [실습용 IAM 사용자 확인](docs/run-log.md#실습용-iam-사용자-확인), [CloudTrail 이벤트의 사용자](docs/cleanup-checklist.md#4-cloudtrail-이벤트) |
| 5 | 자원마다 비용이 시작되는 시점과 다른 이유 | [과금 시작 시점이 자원마다 다른 이유](docs/cleanup-checklist.md#과금-시작-시점이-자원마다-다른-이유), [자원 목록](docs/cleanup-checklist.md#1-자원-목록) |
| 6 | API 키를 환경변수로 둔 기록과 유출 경로 | [키를 코드에 두었다면 유출되는 경로](docs/run-log.md#키를-코드에-두었다면-유출되는-경로), [환경변수 설정](docs/run-log.md#환경변수-설정-키-값은-기록하지-않음) |
| 7 | 문제가 생겼을 때 무엇을 보고 고쳤는지 | [9. 껐다 켰는데 공인 IP와 시작 시각이 그대로임](docs/troubleshooting.md#9-껐다-켰는데-공인-ip와-시작-시각이-그대로임), [전체 오류 기록](docs/troubleshooting.md) |
| 8 | 200 응답이 확인해 준 것과 확인해 주지 못한 것 | [200 응답이 확인해 준 것과 확인해 주지 못한 것](docs/run-log.md#200-응답이-확인해-준-것과-확인해-주지-못한-것) |
| 9 | 키페어를 둔 곳과 잃어버렸을 때 생기는 일 | [키 파일을 잃어버리면 생기는 일](docs/run-log.md#키-파일을-잃어버리면-생기는-일), [키 파일 권한](docs/run-log.md#접속-전-키-파일-권한) |

## 보고서 구성

**개념 → 따라 하기 → 기록하기 → 확인 문제와 답** 순서로 정리하였습니다.

명령 앞의 표시는 실행할 곳입니다. 장소를 헷갈리면 명령이 실패합니다.

| 표시 | 실행할 곳 | 하는 일 |
| --- | --- | --- |
| **[내 컴퓨터]** | macOS 터미널 또는 Windows PowerShell | 키 파일 권한, SSH 접속, GitHub 제출 |
| **[CloudShell]** | AWS 콘솔 안의 터미널 | 계정 확인, 자원 조회 |
| **[서버]** | SSH로 접속한 EC2 안 | 웹 서버, AI API 호출 |

## 미션 한눈에 보기

클라우드 담당자가 되어 시험용 서버 운영할 때의 핵심은 서버를 만드는 것보다 **안전하게 쓰고 끝까지 정리하는 것**입니다.

<img width="800" height="380" alt="구성도: 내 컴퓨터에서 SSH로 서울 리전의 EC2에 접속하고, EC2에서 외부 AI API를 호출" src="images/architecture.png" />

내 컴퓨터에서 SSH로 서버에 들어가, 그 안에서 웹 서버를 켜고 AI API를 호출합니다.

### 학습 목표

- 루트 대신 IAM 사용자를 쓰는 이유와 리전을 정하는 방법
- 인스턴스를 만들고 키페어로 접속하는 절차
- 서버 안에서 웹 서버 응답을 확인하는 방법
- AI API를 호출하고 키를 환경변수로 다루는 방법
- 자원을 정리하고 확인하는 절차와 자원별 과금 시점
- 오류 메시지로 원인을 좁혀 기록하는 방법

### 기록할 문서

단계가 끝날 때마다 바로 기록하여 서버는 지워지더라도 코드 블록을 보고서에 기록을 남겨 확인 가능합니다.

| 문서 | 적을 내용 |
| --- | --- |
| `docs/run-log.md` | IAM 확인, 서버 접속, 웹 서버 응답, AI API 응답, 보너스 비교표 |
| `docs/cleanup-checklist.md` | 자원 점검 표, 정리 후 조회 결과, CloudTrail 이벤트 2건 |
| `docs/troubleshooting.md` | 직접 겪은 오류 메시지 원문과 조치 |
| `README.md` (선택) | 저장소 소개 |

### 주의사항

- 스크린샷 대신 **명령과 출력 글자**를 코드 블록에 붙입니다.
- 직접 실행해 얻은 결과를 기록합니다.
- API 키, 비밀번호, 키 파일은 어느 문서에도 넣지 않습니다.

## 1단계: AWS CLI 설치 (선택)

**AWS CLI**는 터미널에서 AWS를 조회하고 다루는 도구입니다. CloudShell에는 이미 설치되어 있는 경우에는 내 컴퓨터에 설치하지 않아도 미션을 마칠 수 있습니다.

### 따라 하기

- [x] **설치하기**

  [내 컴퓨터] 운영체제에 맞는 명령을 실행합니다. 최신 방법은 [공식 설치 안내](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html)에 있습니다.
- [x] **확인하기**

  [내 컴퓨터] 터미널을 새로 열고 `aws --version`을 실행합니다. `aws-cli/2.`로 시작하면 됩니다. 오류가 나면 컴퓨터를 재부팅한 뒤 다시 확인합니다.

Windows PowerShell

```powershell
msiexec.exe /i https://awscli.amazonaws.com/AWSCLIV2.msi
```

macOS 터미널

```bash
curl "https://awscli.amazonaws.com/AWSCLIV2.pkg" -o "AWSCLIV2.pkg"
sudo installer -pkg AWSCLIV2.pkg -target /
```

내 컴퓨터의 CLI로 AWS를 조회하려면 3단계를 마친 뒤 IAM 사용자에 `SignInLocalDevelopmentAccess` 정책을 추가하고 `aws login`을 실행합니다. 
CLI 2.32.0 이상이 필요합니다. 이 보고서의 조회 명령은 모두 CloudShell 기준입니다.

### 실행 기록: Windows에 설치한 과정

**1. 설치하기**

```
PS C:\Users\사용자명> msiexec.exe /i https://awscli.amazonaws.com/AWSCLIV2.msi
```

<img width="383" height="297" alt="AWS CLI 설치 화면 1" src="https://github.com/user-attachments/assets/7d73fbf7-d570-4834-9c0a-90b26b5f5c45" />

<img width="390" height="302" alt="AWS CLI 설치 화면 2" src="https://github.com/user-attachments/assets/f86a7cbb-8fb4-4fb7-a5de-b5d90f51a94e" />

**2. 재부팅 전 버전 확인**

```
PS C:\Users\사용자명> aws --version
```

<img width="845" height="106" alt="재부팅 전 버전 확인 화면" src="https://github.com/user-attachments/assets/da6660b0-8da2-4763-a968-ad79c60f3012" />

**3. 재부팅 후 버전 확인**

```
PS C:\Users\사용자명> aws --version
aws-cli/2.44.9 Python/3.14.11 Windows/11 exe/AMD64
```

## 2단계: AWS 계정과 AI API 키 준비

### 개념

**클라우드**는 서버와 저장 공간을 인터넷으로 빌려 쓰는 방식입니다. 렌터카처럼 반납하지 않으면 요금이 계속 나옵니다.

**리전**은 AWS 데이터 센터가 모인 지역입니다. 이 미션은 서울 리전(`ap-northeast-2`)만 씁니다. 
자원은 만든 리전에서만 보이므로, 서버가 사라진 것 같다면 리전부터 확인합니다.

**루트 사용자**는 가입할 때 만든 계정으로, 모든 권한을 가진 마스터키입니다. 
**MFA(다중 인증)** 는 비밀번호에 휴대폰 앱 같은 인증을 하나 더하는 방식입니다. 비밀번호가 새어 나가도 로그인을 막아 줍니다.

**요금 플랜**은 무료와 유료가 있습니다. 새 계정은 정해진 크레딧을 받아 쓰므로 `t3.micro`도 공짜가 아니라 **크레딧에서 차감**됩니다.

| 플랜 | 이번 실습의 비용 | 주의할 점 |
| --- | --- | --- |
| 무료 | 크레딧에서 차감 | 6개월이 지나거나 크레딧을 다 쓰면 끝남 |
| 유료 | 크레딧을 넘는 금액이 청구 | 예산 알림 필요 |

가입할 때는 무료 플랜이어도 결제 수단을 등록해야 합니다. AWS 계정을 만든 적이 있으면 새 계정이어도 무료 플랜과 크레딧을 받지 못합니다. 
조건은 [AWS 프리 티어](https://aws.amazon.com/free/free-tier/)에서 확인하세요. 예전에 가입한 계정은 다를 수 있습니다.

> **가입 방식을 확인하세요.** 
> AWS의 새 간편 가입(`Sign up for AWS (new)`)으로 만든 계정은 리전이 자동으로 정해져 서울을 고를 수 없고, 루트 사용자도 없습니다. 
> 콘솔 위쪽에 `New Project`가 보이면 간편 가입 계정입니다. 이 미션에는 루트 사용자 이메일로 가입하는 일반 가입(`advanced`) 계정이 필요합니다.

### 따라 하기

- [x] **루트 사용자에 MFA 설정**

  루트로 로그인 → 오른쪽 위 계정 메뉴 → 보안 자격 증명 → MFA 디바이스 할당
- [x] **요금 플랜과 예상 비용 확인**

  결제 및 비용 관리 홈에서 플랜과 남은 크레딧을 적습니다. 예상 비용은 8단계의 계산을 참고합니다.
- [x] **유료 플랜이면 예산 알림 설정**

  예산(Budgets)에서 월 예산과 이메일 알림을 만듭니다.
- [x] **서울 리전 확인**

  콘솔 오른쪽 위에서 서울을 고릅니다. 리전 선택기가 없는 계정은 쓸 수 없습니다.
- [x] **AI API 키 발급**

  **결제 수단 없이 키를 주는 서비스**를 고릅니다. 이 보고서는 Google Gemini를 예로 듭니다. 
  Google AI Studio(aistudio.google.com)에서 발급하고 비밀번호 관리자에 보관합니다.
- [x] **데이터 사용 정책 확인**

  [Gemini 요금 페이지](https://ai.google.dev/gemini-api/docs/pricing)는 무료 등급의 내용이 제품 개선에 쓰인다고 표시합니다. 
  개인정보는 보내지 않습니다.
- [x] **제출 폴더 준비**

  `cloud-ai-mission` 폴더 안에 `docs` 폴더와 문서 3개를 만듭니다.

**기록하기:** 요금 플랜, 예상 비용, AI 서비스 이름, 데이터 사용 정책에서 확인한 내용 → `run-log.md`

### 확인 문제와 답

**문제 1.** 루트 사용자에 MFA(Multi-Factor Authentication; 다중인증)를 가장 먼저 설정하는 이유는 무엇인가요?

> **답.** 루트는 모든 권한을 가져 정보가 새면 피해가 가장 큽니다.
>         다른 장치를 이용해서 한번 더 인증하는 MFA가 있으면 비밀번호가 새어 나가도 로그인을 막을 수 있습니다.

## 3단계: 실습용 IAM 사용자 만들기

### 개념

**IAM**은 누가 어떤 AWS 자원을 쓸 수 있는지 관리합니다. root가 마스터키라면 IAM 사용자는 필요한 문만 열리는 출입증입니다.
필요한 만큼만 권한을 주는 것을 **최소 권한 원칙**이라고 합니다.

| 붙일 정책 | 할 수 있는 일 | 이 정책을 지우면 |
| --- | --- | --- |
| `AmazonEC2FullAccess` | 서버, 디스크, 키페어, 보안 그룹을 만들고, 보고, 지우기 | 서버를 만들 수 없음 |
| `AWSCloudShellFullAccess` | 브라우저 안의 터미널(CloudShell) 열고 쓰기 | aws명령 실행창인 CloudShell이 안열림 |
| `AWSCloudTrail_ReadOnlyAccess` | 누가 언제 무엇을 했는지 생성/종료 기록 확인 | 작업기록을 볼 수 없음 |

**ARN**은 AWS의 사용자나 자원을 가리키는 전체 이름입니다. 누구인지는 알려 주지만 어떤 권한이 있는지는 알려 주지 않습니다.

### 따라 하기

- [x] **사용자 생성**

  루트로 로그인한 상태에서 IAM → 사용자 → 사용자 생성을 누릅니다. 이름은 `mission-user`로 하고 콘솔 액세스를 켭니다.
- [x] **권한 부여**

  직접 정책 연결에서 위의 정책 3개를 검색해 체크합니다. `AdministratorAccess`는 붙이지 않습니다.
- [x] **IAM 사용자로 다시 로그인**

  마지막 화면의 콘솔 로그인 URL을 저장하고 루트에서 로그아웃합니다. 그 URL로 로그인해 리전을 서울로 맞춥니다.
- [x] **신분 확인**

  [CloudShell] 콘솔 위쪽의 CloudShell 아이콘을 누르고 실행합니다.

```bash
aws sts get-caller-identity
```

| 출력 항목 | 뜻 |
| --- | --- |
| `Account` | AWS 계정의 12자리 번호 |
| `UserId` | 사용자의 고유 식별자 |
| `Arn` | 끝이 `:user/mission-user`면 성공, `:root`면 다시 로그인 |

**기록하기:** 명령과 출력 전체 → `run-log.md`

### 확인 문제와 답

**문제 2.** 루트 사용자가 있는데 왜 IAM 사용자를 따로 만들까요?

> **답.** IAM 사용자에게 필요한 권한만 주면 사고가 나도 피해 범위가 줄고, 누가 작업했는지 구별됩니다.

## 4단계: 인스턴스 만들고 SSH 접속하기

### 개념: 함께 생기는 자원

**EC2**는 AWS의 서버 대여 서비스이고, 빌린 서버 한 대를 **인스턴스**라고 합니다. 정리할 때 빠뜨리지 않도록 다섯 가지를 기억합니다.

| 자원 | 비유 | 역할 | 식별자 |
| --- | --- | --- | --- |
| EC2 인스턴스 | 컴퓨터 본체 | 프로그램 실행 | `i-...` |
| EBS 볼륨 | 디스크 | 운영체제와 파일 저장 | `vol-...` |
| 키페어 | 자물쇠와 열쇠 | 접속하는 사람 확인 | `key-...` |
| 보안 그룹 | 출입문 경비원 | 연결 허용 또는 차단 | `sg-...` |
| 공인 IPv4 주소 | 집 주소 | 인터넷에서 서버를 찾음 | 주소 자체 |

### 개념: 서버로 들어가는 두 관문

**보안 그룹**은 어디에서 왔는지, **키페어**는 누구인지를 확인합니다. 둘 다 통과해야 접속됩니다.

- **퍼블릭 키**는 자물쇠이며 서버에 저장됩니다.
- **프라이빗 키**는 열쇠이며 내려받은 `.pem` 파일입니다. 잃어버리면 다시 받을 수 없습니다.
- **SSH**는 멀리 있는 서버에 암호화해 접속하는 방법입니다. 기본 **포트**는 22번입니다.

SSH 규칙에서 포트는 22번, 소스는 **내 IP**입니다. 내 IP는 `192.168.x.x` 같은 내부 주소가 아니라 인터넷에서 보이는 공인 IP입니다.

| 소스 | 뜻 | 이 미션에서 |
| --- | --- | --- |
| `203.0.113.7/32` | 이 주소 하나만 | 맞는 설정 |
| `0.0.0.0/0` | 전 세계 누구나 | 쓰면 안 됨 |

### 따라 하기: 서버 만들기

EC2 → 인스턴스 → 인스턴스 시작에서 아래처럼 고릅니다.

| 항목 | 값 | 이유 |
| --- | --- | --- |
| 이름 | `mission3-1` | 목록에서 구분 |
| 운영체제 | Ubuntu Server LTS | Python 3.10 이상이 기본 설치 |
| 유형 | `t3.micro` | 미션 지정 |
| 키페어 | `mission3-1-key`, `.pem` | 1개만 생성 |
| 보안 그룹 | `mission3-1-web` | 정리할 때 찾기 쉬움 |
| SSH 소스 | 내 IP | 다른 곳의 접속 차단 |
| HTTP/HTTPS 허용 | 체크하지 않음 | 서버 안에서만 확인 |
| 퍼블릭 IP 자동 할당 | 활성화 | SSH 접속에 필요 |
| 스토리지 | 8GiB, 종료 시 삭제 예 | 디스크도 함께 삭제 |
| 크레딧 사양 | 스탠다드 | 추가 CPU 요금 방지 |

- [x] **설정을 다시 보고 인스턴스 1대 시작**

  이때부터 요금이 발생합니다.
- [x] **식별자와 생성 시각 조회**

  [CloudShell] 명령 A를 실행하고 **바로** 적습니다. `LaunchTime`은 껐다 켜면 바뀝니다.
- [x] **SSH 허용 출처 조회**

  [CloudShell] 명령 B를 실행해 22번의 출처가 `내 IP/32` 하나인지 봅니다.

명령 A. 식별자와 생성 시각 [CloudShell]

```bash
export AWS_DEFAULT_REGION=ap-northeast-2

aws ec2 describe-instances --output table \
  --filters Name=tag:Name,Values=mission3-1 \
  --query 'Reservations[].Instances[].{
    ID:InstanceId, State:State.Name, Launch:LaunchTime,
    PublicIP:PublicIpAddress, PrivateIP:PrivateIpAddress}'

aws ec2 describe-volumes --output table \
  --query 'Volumes[].{ID:VolumeId,Created:CreateTime,Size:Size}'

aws ec2 describe-key-pairs --output table \
  --query 'KeyPairs[].{ID:KeyPairId,Name:KeyName,Created:CreateTime}'
```

명령 B. 보안 그룹 [CloudShell]

```bash
aws ec2 describe-security-groups --output json \
  --filters Name=group-name,Values=mission3-1-web \
  --query 'SecurityGroups[].{ID:GroupId,Name:GroupName,
    Rules:IpPermissions[].{Port:FromPort,Source:IpRanges[].CidrIp}}'
```

시각은 UTC로 나옵니다. 한국 시간(KST)은 9시간을 더합니다. `docs`의 기록은 모두 UTC로 통일했습니다.

### 따라 하기: 접속하기

- [x] **키 파일 권한 제한**

  [내 컴퓨터] 키 파일을 홈 폴더의 `.ssh`로 옮기고 명령 C 또는 D를 실행합니다. SSH는 다른 사람도 읽을 수 있는 키 파일을 거부합니다.
- [x] **SSH 접속**

  [내 컴퓨터] 명령 E를 실행합니다. CloudShell은 IP가 달라 보안 그룹에 막힙니다. 처음 나오는 질문에는 `yes`를 입력합니다.
- [x] **서버 안에서 명령 실행**

  [서버] `whoami`, `hostname`, `python3 --version`을 실행합니다.

명령 C. 키 파일 권한 [내 컴퓨터: macOS / Linux]

```bash
chmod 400 ~/.ssh/mission3-1-key.pem
ls -l ~/.ssh/mission3-1-key.pem
```

명령 D. 키 파일 권한 [내 컴퓨터: Windows PowerShell]

```powershell
$key = "$HOME\.ssh\mission3-1-key.pem"
icacls $key /inheritance:r
icacls $key /grant:r "$($env:USERNAME):(R)"
icacls $key
```

명령 E. 접속 [내 컴퓨터]

```bash
ssh -i ~/.ssh/mission3-1-key.pem ubuntu@공인IP
```

`400`은 소유자만 읽을 수 있다는 뜻입니다. `ls` 결과가 `-r--------`로 시작하면 됩니다. 
`whoami`는 `ubuntu`, `hostname`은 보통 `ip-172-31-5-10`처럼 사설 IP가 들어간 이름이 나옵니다.

Amazon Linux 2023을 골랐다면 계정 이름이 `ec2-user`이고, `python3.11`을 따로 설치해야 합니다.

**기록하기:** 명령 A~E의 출력, 키페어 이름과 보관 위치, 서버 안에서 실행한 결과 → `run-log.md`

### 확인 문제와 답

**문제 3.** SSH 소스를 `0.0.0.0/0`으로 두면 무엇이 문제인가요?

> **답.** 전 세계 어디서나 22번에 접속을 시도할 수 있습니다. 내 IP/32로 좁혀야 합니다.

**문제 4.** 어제 집에서 되던 접속이 오늘 도서관에서는 `Connection timed out`입니다. 무엇부터 확인할까요?

> **답.** 장소가 바뀌어 내 공인 IP가 달라졌습니다. 보안 그룹의 SSH 소스를 내 IP로 다시 설정합니다.

## 5단계: 웹 서버 켜고 응답 확인하기

### 개념

**웹 서버**는 요청을 받으면 페이지를 돌려주는 프로그램입니다. 식당에 비유하면 요청은 주문, 응답은 음식이고, **HTTP**는 주문하고 내주는 규칙입니다.

`localhost`는 명령을 실행하는 컴퓨터 자신입니다. 서버 안에서 부르면 보안 그룹을 지나지 않으므로 80번 포트를 외부에 열 필요가 없습니다.

### 따라 하기

- [x] **Nginx 설치와 실행**
- [x] **응답할 페이지 작성**
- [x] **HTTP 200 확인**

[서버]

```bash
sudo apt update
sudo apt install -y nginx
sudo systemctl enable --now nginx

echo '<h1>mission3-1</h1>' | sudo tee /var/www/html/index.html

curl -s -i http://localhost/
```

| 명령 | 하는 일 |
| --- | --- |
| `sudo` | 관리자 권한으로 실행 |
| `apt update` | 설치할 수 있는 프로그램 목록을 새로 받음 |
| `apt install -y nginx` | Nginx 설치. 확인 질문에는 자동으로 예 |
| `systemctl enable --now` | 지금 켜고, 서버가 재시작해도 자동 실행 |
| `tee` | 받은 글자를 파일에 저장 |
| `curl -i` | 응답의 헤더와 본문을 함께 표시 |

### 응답 읽기

응답은 상태줄, 헤더, 본문 순서입니다. 버전과 시각은 환경마다 다릅니다.

```
HTTP/1.1 200 OK            ← 상태줄: 성공
Server: nginx/...          ← 헤더: 응답한 프로그램
Content-Type: text/html
                           ← 빈 줄: 헤더 끝
<h1>mission3-1</h1>        ← 본문: 내가 쓴 페이지
```

| 결과 | 뜻 | 확인할 것 |
| --- | --- | --- |
| `200 OK` | 성공 | 상태줄과 `Server` 줄 기록 |
| `Connection refused` | 웹 서버가 꺼져 있음 | `systemctl status nginx` |
| `403 Forbidden` | 권한이 없거나 기본 페이지가 없음 | 파일 권한, `index.html` |
| `404 Not Found` | 요청한 파일이 없음 | 주소와 파일 위치 |

**기록하기:** 실행한 명령, 상태줄, `Server` 줄 → `run-log.md`

### 확인 문제와 답

**문제 5.** 서버 안의 `curl`은 200인데 내 브라우저에서는 페이지가 열리지 않습니다. 왜 그럴까요?

> **답.** 웹 서버는 정상입니다. 보안 그룹에서 80번을 열지 않아 외부 연결만 막힌 것이며, 의도한 설정입니다.

## 6단계: AI API 호출하고 키 관리하기

### 개념

**API**는 프로그램끼리 요청과 응답을 주고받는 창구입니다. **API 키**는 누가 요청했는지 증명하는 비밀값이라, 남이 얻으면 내 이름으로 호출할 수 있습니다.

키를 코드에 쓰면 GitHub에 올라가고, 나중에 지워도 이전 커밋에 남습니다. 그래서 코드 밖의 **환경변수**에 두고, 코드에는 이름만 씁니다.

환경변수도 설정하는 방법에 따라 키가 파일에 남습니다.

| 방법 | 키가 남을 수 있는 곳 | 특징 |
| --- | --- | --- |
| `read -rs` 후 `export` | 메모리 | 로그아웃하면 사라짐 |
| `export 이름="키"` 직접 입력 | 메모리와 `~/.bash_history` | 명령 기록에 남음 |
| `~/.bashrc`에 저장 | 디스크 | 재접속해도 계속 남음 |
| `.env` 파일 | 디스크 | 저장소에 올릴 위험 |

### 따라 하기: 키 설정

API는 서버 안에서 호출하므로 키도 **SSH로 접속한 서버**에서 설정합니다.

- [x] **키 입력**

  [서버] 아래 한 줄을 실행하고 키를 붙여 넣은 뒤 Enter를 누릅니다. 화면에 아무것도 보이지 않는 것이 정상입니다.

```bash
read -rs GEMINI_API_KEY
```

- [x] **내보내고 확인**

  [서버] 키를 화면에 출력하지 않고 길이만 확인합니다.

```bash
export GEMINI_API_KEY
echo "길이: ${#GEMINI_API_KEY}"
```

### 따라 하기: 호출

- [x] **코드 저장**

  [서버] `nano call_ai.py`를 실행해 아래 코드를 붙여 넣습니다. Ctrl+O, Enter, Ctrl+X로 저장하고 나옵니다.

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

- [x] **실행과 응답 확인**

  [서버] `python3 call_ai.py`를 실행합니다. 상태 코드 200과 JSON이 나오면 성공입니다.

코드는 네 가지 일을 합니다.

1. `os.environ`으로 환경변수에서 키를 읽습니다.
2. 질문을 JSON으로 만듭니다.
3. 키를 헤더에 담아 요청을 보냅니다.
4. 상태 코드와 응답 원문을 출력합니다. 실패해도 오류 본문을 보여 줍니다.

응답의 `text`는 답변, `modelVersion`은 모델 이름, `usageMetadata`는 사용량입니다. 
모델 이름은 바뀔 수 있으므로 404가 나오면 AI Studio에서 무료로 쓸 수 있는 이름을 확인합니다.

### 따라 하기: 남은 키 검사

- [x] **파일과 명령 기록 검사**

  [서버] 파일 이름이 나오면 그 파일에서 키를 지우고 다시 검사합니다.

```bash
history -a
grep -rlF -- "${GEMINI_API_KEY:?}" ~ || echo "남은 키 없음"
```

키가 GitHub에 올라갔다면 발급 화면에서 폐기하고 새로 받습니다.

**기록하기:** 키 값을 뺀 설정 명령, 요청과 응답 원문, 검사 결과, 이 방법을 고른 이유와 키가 저장될 수 있는 곳 → `run-log.md`

### 확인 문제와 답

**문제 6.** `export GEMINI_API_KEY="실제 키"`로 입력하면 왜 위험할까요?

> **답.** 명령 기록 파일 `~/.bash_history`에 키가 남을 수 있습니다. `read -rs`로 입력하면 명령 기록에 남지 않습니다.

**문제 7.** 실수로 API 키를 GitHub에 올렸습니다. 파일에서 지우면 충분할까요?

> **답.** 충분하지 않습니다. 이전 커밋에 남고 이미 복사됐을 수 있습니다. 키를 폐기하고 새로 받습니다.

## 7단계: 껐다가 다시 켜기 (보너스, 선택)
```
- 7단계 보너스는 서버가 있어야 하므로 8단계보다 먼저 합니다.
- 서버를 만든 뒤에는 중간에 그만두더라도 **8단계 정리는 꼭 마칩니다.** 그러지 않으면 요금이 계속 나옵니다.
```

### 개념

콘솔의 **중지**와 **종료**는 결과가 전혀 다릅니다. 중지는 전원을 끄는 것이고, 종료는 컴퓨터를 버리는 것입니다.

<img width="800" height="116" alt="인스턴스 상태: 시작 중, 실행 중, 중지됨, 종료됨" src="images/instance-states.png" />

중지 후 시작은 재부팅과도 다릅니다. 재부팅은 공인 IP가 그대로지만, 중지했다가 시작하면 새 IP를 받습니다.

무엇이 남는지는 **어디에 저장되어 있었는가**로 판단합니다.

| 대상 | 저장된 곳 | 껐다 켠 뒤 |
| --- | --- | --- |
| 홈 폴더의 파일, Nginx | EBS 볼륨 | 남음 |
| 환경변수, `/dev/shm` 파일 | 메모리 | 사라짐 |
| 인스턴스 ID, 볼륨 ID, 사설 IP | AWS의 자원 정보 | 남음 |
| 자동으로 받은 공인 IPv4 | AWS가 빌려준 주소 | 새 주소로 바뀜 |
| `LaunchTime` | 인스턴스 정보 | 새 시각으로 바뀜 |

이 표는 예상입니다. 제출물에는 직접 확인한 값을 적습니다.

### 따라 하기

- [x] **비교할 파일 만들기**

  [서버] 명령 F를 실행합니다.
- [x] **끄기 전 상태 기록**

  [서버] 명령 G를 실행하고, [CloudShell] 4단계의 명령 A도 다시 실행합니다.
- [x] **중지 후 다시 시작**

  EC2 콘솔에서 **중지** → 중지됨 확인 → **시작**을 누릅니다. **종료는 누르지 않습니다.**
- [x] **새 주소로 접속해 비교**

  새 공인 IP로 SSH 접속해 명령 G와 A를 다시 실행합니다.

명령 F. 비교용 파일 [서버]

```bash
echo "disk test" > ~/keep.txt
echo "memory test" > /dev/shm/gone.txt
```

명령 G. 상태 확인 [서버]

```bash
cat ~/keep.txt
cat /dev/shm/gone.txt
echo "API 키: ${GEMINI_API_KEY:+설정됨}"
systemctl is-active nginx
```

**기록하기**

- 남은 것과 사라진 것의 비교표, 서버를 오래 켜 둘 때 먼저 확인할 것 → `run-log.md`
- **새 공인 IP는 `cleanup-checklist.md`에만** 적습니다. `run-log.md`의 처음 주소는 고치지 않습니다.

### 확인 문제와 답

**문제 8.** 서버를 껐다 켜니 AI API 호출이 실패합니다. 무엇이 사라졌을까요?

> **답.** 메모리에만 있던 환경변수가 사라졌습니다. 키를 다시 설정합니다.

**문제 9.** 서버를 중지했는데도 요금이 나옵니다. 어디에서 나올까요?

> **답.** EBS 볼륨입니다. 지울 때까지 할당한 용량만큼 과금됩니다.

## 8단계: 자원 정리하고 비용 확인하기

### 개념: 요금은 언제 시작하고 끝날까

| 자원 | 시작 | 끝 | 요금 |
| --- | --- | --- | --- |
| EC2 인스턴스 | 실행 중이 될 때 | 중지 또는 종료 | 시간당 약 0.013달러 |
| EBS 볼륨 | 만들어질 때 | 볼륨을 지울 때 | 할당한 용량과 기간 |
| 공인 IPv4 | 할당될 때 | 반납될 때 | 시간당 0.005달러 |
| 키페어, 보안 그룹 | 없음 | 없음 | 별도 요금 없음 |

서버를 3시간 쓰면 (0.013 + 0.005) × 3 = 약 0.054달러이고, 볼륨은 1센트 미만입니다. 
한 달을 잊고 두면 약 13달러와 볼륨 요금이 됩니다.

가격은 바뀔 수 있습니다. [온디맨드 요금](https://aws.amazon.com/ec2/pricing/on-demand/), [EBS 요금](https://aws.amazon.com/ebs/pricing), [공인 IPv4 안내](https://aws.amazon.com/blogs/aws/new-aws-public-ipv4-address-charge-public-ip-insights)를 직접 확인하고 설명합니다.

### 따라 하기: 삭제

- [x] **기록 확인**

  종료하면 서버 안의 내용은 되돌릴 수 없습니다. `run-log.md`에 빠진 출력이 없는지 먼저 봅니다.
- [x] **환경변수에서 키 제거**

  [서버] `unset GEMINI_API_KEY`를 실행하고 `exit`로 나옵니다. 이번 실습에서는 `exit`로 접속을 끊어 키가 사라진 것을 확인했습니다.
- [x] **인스턴스 종료**

  인스턴스 종료(삭제)를 누르고 **종료됨**이 될 때까지 기다립니다.
- [x] **볼륨 확인**

  목록이 비었는지 봅니다. 이번 볼륨이 남아 있으면 지웁니다.
- [x] **보안 그룹 삭제**

  `mission3-1-web`을 지웁니다. `default`는 원래 있던 것이므로 둡니다.
- [x] **키페어와 키 파일 삭제**

  AWS의 `mission3-1-key`를 지우고, 내 컴퓨터의 `.pem` 파일도 지웁니다.

순서는 인스턴스가 먼저입니다. 서버가 쓰고 있는 볼륨과 보안 그룹은 지울 수 없습니다.

### 따라 하기: 다시 조회

삭제 버튼을 누른 것과 실제로 지워진 것은 다릅니다.

- [x] **자원 재조회**

  [CloudShell] 명령 H를 실행하고, 콘솔 목록의 개수 표시도 옮겨 적습니다.
- [x] **CloudTrail 이벤트 2건 확인**

  [CloudShell] 명령 I를 실행합니다. 보이지 않으면 몇 분 뒤 다시 조회합니다.

명령 H. 재조회 [CloudShell]. `i-...`는 내 인스턴스 ID로 바꿉니다.

```bash
export AWS_DEFAULT_REGION=ap-northeast-2
IID=i-...

aws ec2 describe-instances --instance-ids $IID --output text \
  --query 'Reservations[].Instances[].State.Name'
aws ec2 describe-volumes --query 'length(Volumes)'
aws ec2 describe-key-pairs --query 'length(KeyPairs)'
aws ec2 describe-security-groups --output text \
  --query 'SecurityGroups[].GroupName'
```

| 자원 | 정리됐다는 증거 | 이유 |
| --- | --- | --- |
| 인스턴스 | 상태가 `terminated` | 종료해도 한동안 목록에 남음 |
| 볼륨, 키페어 | 개수가 0 | 지우면 목록에서 사라짐 |
| 보안 그룹 | 지운 이름이 없음 | `default`는 남음 |
| 공인 IPv4 | 인스턴스의 종료 상태 | 조회할 목록이 없음 |

다른 실습의 자원이 있으면 0이 아닐 수 있습니다. 그때는 이번에 만든 식별자가 없는지 봅니다.

### CloudTrail로 생성과 종료 확인

**CloudTrail**은 누가, 언제, 무엇을 했는지 남기는 계정의 CCTV입니다. 
`RunInstances`는 생성, `TerminateInstances`는 종료 기록입니다. 
볼륨이나 키페어까지 지워졌다는 증거는 아니므로 명령 H도 함께 필요합니다.

명령 I. 이벤트 조회 [CloudShell]. 명령 H와 같은 창에서 실행합니다.

```bash
aws cloudtrail lookup-events --output table \
  --lookup-attributes \
    AttributeKey=ResourceName,AttributeValue=$IID \
  --query 'Events[].{Event:EventName,Time:EventTime,User:Username}'
```

- 조회 조건은 한 번에 하나만 쓸 수 있습니다. 인스턴스 ID로 찾으면 두 이벤트가 함께 나옵니다.
- 최근 90일의 기록을 해당 리전에서 조회합니다([CloudTrail 문서](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events-cli.html)).
- 인스턴스의 최초 생성 시각을 놓쳤다면 `RunInstances` 시각으로 확인합니다.

### 기록하기: `cleanup-checklist.md`

아래 표를 옮겨 빈칸을 채웁니다. 명령 H와 I의 출력도 붙이고, 이벤트 2건의 시각, 사용자, 인스턴스 ID를 적습니다.

| 자원 | 식별자 | 생성 시각 | 과금 시작 시점 | 정리 후 조회 결과 |
| --- | --- | --- | --- | --- |
| EC2 인스턴스 |  |  |  | (상태 표시) |
| 키페어 |  |  |  | (목록 개수) |
| EBS 볼륨 |  |  |  | (목록 개수) |
| 보안 그룹 |  | 해당없음 |  | (지운 이름이 없는지) |
| 공인 IPv4 주소 | (주소) | 해당없음 |  | (인스턴스 종료 상태) |

### 확인 문제와 답

**문제 10.** 보안 그룹을 지우려는데 `DependencyViolation`이 나옵니다. 어떻게 할까요?

> **답.** 인스턴스가 아직 보안 그룹을 쓰고 있습니다. 종료됨이 된 뒤 다시 지웁니다.

**문제 11.** `TerminateInstances` 기록만 있으면 모든 자원이 정리됐다고 말할 수 있을까요?

> **답.** 말할 수 없습니다. 인스턴스를 종료한 기록일 뿐이므로 볼륨, 키페어, 보안 그룹은 따로 조회합니다.

## 9단계: 점검하고 제출하기

### 개념: 좋은 오류 기록

오류 메시지는 어디에서 막혔는지 알려 주는 단서입니다. 고치기 전에 원문부터 복사합니다.

1. **어디서 났나?** 내 컴퓨터, CloudShell, 서버, AI API 중 하나로 좁힙니다.
2. **무슨 종류인가?** 응답이 없는지, 거절됐는지, 대상을 못 찾았는지 봅니다.
3. **한 번에 하나만 바꾼다.** 여러 개를 바꾸면 원인을 알 수 없습니다.

> **상황:** 집에서 접속하던 서버에 도서관에서 접속하려고 했다.
>
> **메시지:** `ssh: connect to host 203.0.113.10 port 22: Connection timed out`
>
> **원인:** 거절이 아니라 시간 초과여서 네트워크를 먼저 의심했다. 보안 그룹의 소스가 집 IP였다.
>
> **조치:** 소스를 현재 IP로 바꾸고 다시 접속해 성공했다.

### 따라 하기: 마지막 점검

- [x] 오류 메시지 원문과 조치가 `troubleshooting.md`에 짝으로 있다
- [x] 자원 식별자가 `run-log.md`와 `cleanup-checklist.md`에서 같다 (보너스로 바뀐 공인 IPv4만 예외)
- [x] CloudTrail 이벤트 2건에 시각, 사용자, 인스턴스 ID가 있다
- [x] 스크린샷 대신 출력 원문이 코드 블록에 있다
- [x] 선택 이유와 과금 설명을 했다
- [x] API 키, 비밀번호, `.pem` 파일이 없다
- [ ] 학습 목표 6가지를 문서를 보지 않고 설명할 수 있다

### 따라 하기: GitHub에 제출

- [x] **빈 저장소 만들기**

  GitHub에서 `cloud-ai-mission`을 만듭니다. README, .gitignore, license는 추가하지 않습니다.
- [x] **올릴 파일 확인**

  [내 컴퓨터] `cloud-ai-mission` 폴더에서 아래를 실행합니다. 목록에 `.pem`이나 `.env`가 있으면 멈춥니다.

```bash
git init
git add .
git status
```

- [ ] **커밋하고 push하기**

  [내 컴퓨터] `내계정`은 실제 GitHub 아이디로 바꿉니다.

```bash
git commit -m "미션 3-1 산출물"
git branch -M main
git remote add origin https://github.com/내계정/cloud-ai-mission.git
git push -u origin main
```

- [ ] **URL 제출**

  저장소에서 문서 3개가 열리는지 보고 URL을 제출합니다. 비공개 저장소라면 채점자를 초대합니다.

공개 저장소이므로 계정 번호와 내 컴퓨터의 공인 IP는 가렸습니다. 서버의 공인 IP는 이미 반납된 주소입니다.

## 부록 A. 오류 사전

| 메시지 | 뜻 | 확인할 것 |
| --- | --- | --- |
| `Connection timed out` (SSH) | 서버까지 닿지 못함 | 인스턴스 상태, 최신 공인 IP, 보안 그룹의 내 IP, 와이파이의 22번 차단 |
| `Permission denied (publickey)` | 닿았지만 인증 실패 | 키 파일, 계정 이름 |
| `UNPROTECTED PRIVATE KEY FILE` | 키 파일을 다른 사람도 읽을 수 있음 | 명령 C 또는 D |
| `UnauthorizedOperation` | IAM 권한이 없음 | 정책 3개, 리전 |
| `DependencyViolation` | 다른 자원이 쓰고 있음 | 인스턴스가 종료됨인지 |
| `Connection refused` (curl) | 웹 서버가 꺼져 있음 | `systemctl status nginx` |
| API 400, 401 | 요청이나 키가 잘못됨 | 응답 본문의 `message` |
| API 403 | 권한이 없거나 차단됨 | 키 권한, 지원 지역 |
| API 404 | 모델을 찾을 수 없음 | 모델 이름 |
| API 429 | 호출 한도를 넘음 | 잠시 뒤 다시 호출 |
| `src refspec main does not match any` | 커밋이 없거나 브랜치 이름이 다름 | `git commit` 성공 여부, `git branch -M main` |
| `Repository not found` (git) | 주소나 계정이 다름 | `git remote -v` |

실습하면서 직접 겪은 오류는 [docs/troubleshooting.md](docs/troubleshooting.md)에 있습니다.

## 부록 B. 용어 정리

| 용어 | 한 줄 뜻 |
| --- | --- |
| 리전 | AWS 데이터 센터가 모인 지역 |
| 루트 사용자 | 계정의 모든 권한을 가진 사용자 |
| IAM | 사용자와 권한을 관리하는 서비스 |
| ARN | AWS 자원과 사용자를 가리키는 전체 이름 |
| MFA | 비밀번호에 인증을 하나 더하는 로그인 방식 |
| AWS CLI | 터미널에서 AWS를 다루는 도구 |
| CloudShell | 브라우저에서 쓰는 AWS 터미널 |
| 인스턴스 | 클라우드에서 빌린 서버 한 대 |
| EBS 볼륨 | 인스턴스에 연결하는 디스크 |
| 키페어 | 접속할 때 쓰는 자물쇠와 열쇠 한 쌍 |
| 보안 그룹 | 허용할 포트와 출처의 목록 |
| SSH | 다른 컴퓨터에 암호화해 접속하는 방법 |
| 포트 | 서버의 어느 프로그램으로 갈지 정하는 번호 |
| localhost | 명령을 실행하는 컴퓨터 자신 |
| API | 프로그램끼리 요청과 응답을 주고받는 창구 |
| 환경변수 | 코드 밖에서 프로그램에 전달하는 값 |
| CloudTrail | 계정에서 일어난 작업의 기록 |

## 부록 C. 미션을 통해 학습한 내용 정리

미션에서 할 일을 **누가, 어디에서 하는지**에 따라 나누어 정리했습니다.
루트 사용자는 계정 준비에만 쓰고, 미션 본 작업은 IAM 사용자로 합니다.

| 구분 | 사용자와 장소 | 하는 일 |
| --- | --- | --- |
| C-1 | 루트 사용자, AWS 콘솔 | 계정 보호, 비용 확인, IAM 사용자 생성 |
| C-2 | AI 서비스 사이트 | API 키 발급, 데이터 정책 확인 |
| C-3 | IAM 사용자, 콘솔과 CloudShell | 서버 만들기와 조회 |
| C-4 | 내 컴퓨터와 서버 안 | SSH 접속, 웹 서버, AI API 호출 |
| C-5 | IAM 사용자, 콘솔과 CloudShell | 보너스, 자원 정리, 재조회 |
| C-6 | 내 컴퓨터, GitHub | 문서 정리와 제출 |

### C-1. 루트 사용자로 할 일 (계정 준비)

- [x] 루트 MFA 설정
- [x] 요금 플랜과 예상 비용 확인
- [x] 유료 플랜이면 예산 알림 만들기
- [x] 서울 리전을 고를 수 있는지 확인
- [x] IAM 사용자 `mission-user` 만들기 (콘솔 액세스 켜기)
- [x] 정책 3개 연결: `AmazonEC2FullAccess`, `AWSCloudShellFullAccess`, `AWSCloudTrail_ReadOnlyAccess`
- [x] 콘솔 로그인 URL 저장
- [x] 루트 로그아웃

### C-2. AWS 밖에서 준비할 일

- [x] AI 서비스를 정하고 API 키 발급 (Gemini, 결제 수단 등록 없이)
- [x] 키 발급 화면에서 데이터 사용 정책 확인

### C-3. IAM 사용자로 할 일 1: 서버 만들기

- [x] 저장한 URL로 로그인하고 리전을 서울로 변경
- [x] CloudShell에서 `aws sts get-caller-identity` 실행하고 기록
- [x] 키페어 1개, 보안 그룹, 인스턴스 1대 만들기 (`t3.micro`, 볼륨 8~10GiB, SSH 22번은 내 IP만)
- [x] 식별자와 생성 시각 조회 (인스턴스, 키페어, EBS 볼륨, 보안 그룹, 공인 IPv4)
- [x] 보안 그룹의 22번 허용 출처를 조회하고 기록

### C-4. 내 컴퓨터와 서버 안에서 할 일

- [x] [내 컴퓨터] 키 파일 권한을 나만 읽도록 제한하고 출력 기록
- [x] [내 컴퓨터] SSH로 접속
- [x] [서버] `whoami`, `hostname` 실행하고 기록
- [x] [서버] Nginx 설치, 페이지 작성, HTTP 200 상태줄과 `Server` 줄 기록
- [x] [서버] API 키를 환경변수로 설정 (키 값은 기록하지 않음)
- [x] [서버] AI API 호출, 요청과 상태 코드, 응답 원문 기록
- [x] [서버] 파일과 명령 기록에 남은 키를 확인하고 제거

### C-5. IAM 사용자로 할 일 2: 보너스와 정리

- [x] (보너스) 인스턴스 중지 후 다시 시작하기
  - 남은 것과 사라진 것의 비교표, 오래 켜 둘 때 먼저 확인할 것 → `run-log.md`
  - 새 공인 IPv4 → `cleanup-checklist.md`에만
- [x] 종료 전에 `run-log.md`에 빠진 출력이 없는지 확인
- [x] 인스턴스 종료 → EBS 볼륨이 지워졌는지 확인 → 보안 그룹, 키페어 삭제
- [x] 내 컴퓨터의 `.pem` 파일 삭제
- [x] 자원을 다시 조회하고 결과 기록
- [x] CloudTrail에서 `RunInstances`, `TerminateInstances` 확인 (시각, 사용자, 인스턴스 ID 기록)

### C-6. 문서 정리와 제출

- [x] `run-log.md`: 키페어 이름과 보관 위치, 환경변수 방식을 고른 이유, 키가 저장될 수 있는 곳
- [x] `cleanup-checklist.md`: 자원 5개 표, 자원별 과금 시작 시점과 비용 설명 (자신의 말로)
- [x] `troubleshooting.md`: 겪은 오류 메시지 원문과 조치
- [x] API 키, 비밀번호, `.pem` 파일이 저장소에 없는지 확인
- [ ] GitHub에 push하고 저장소 URL 제출

### 꼭 지킬 순서

1. **보너스는 정리보다 먼저** 합니다. 종료한 인스턴스는 다시 켤 수 없습니다.
2. **인스턴스를 가장 먼저 종료**합니다. "종료됨"이 되어야 보안 그룹을 지울 수 있습니다.
3. **오류는 생길 때마다** 바로 적습니다. 나중에는 원문을 찾기 어렵기 때문입니다.
