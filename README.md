# 미션 3-1: 클라우드에 내 작업 공간 만들고 AI 붙여 보기

## 1단계 : AWS CLI 설치

### - 설치하기
```
Windows PowerShell
PS C:\Users\사용자명>msiexec.exe /i https://awscli.amazonaws.com/AWSCLIV2.msi
```
<img width="383" height="297" alt="image" src="https://github.com/user-attachments/assets/7d73fbf7-d570-4834-9c0a-90b26b5f5c45" />

<img width="390" height="302" alt="image" src="https://github.com/user-attachments/assets/f86a7cbb-8fb4-4fb7-a5de-b5d90f51a94e" />


### - 재부팅전 버전 확인 [AWS CLI 설치후 확인 오류시 컴퓨터 재부팅하기]
```
PS C:\Users\사용자명> aws --version
```

<img width="845" height="106" alt="image" src="https://github.com/user-attachments/assets/da6660b0-8da2-4763-a968-ad79c60f3012" />


### - 재부팅후 AWS CLI 설치 확인하기      
```
터미널을 새로 열고 aws --version을 실행합니다. aws-cli/2.로 시작하면 됩니다.
PS C:\Users\사용자명> aws --version
aws-cli/2.44.9 Python/3.14.11 Windows/11 exe/AMD64
```


### AWS 서울 리전(ap-northeast-2)에서 EC2 한 대를 만들고, 웹 서버 응답과 AI API 호출을 확인한 뒤 정리한 기록이다.

| 문서 | 내용 |
| --- | --- |
| [docs/run-log.md](docs/run-log.md) | 인스턴스와 AI API 실행 기록 |
| [docs/cleanup-checklist.md](docs/cleanup-checklist.md) | 자원 점검과 정리 체크리스트 |
| [docs/troubleshooting.md](docs/troubleshooting.md) | 오류와 조치 기록 |
| [scripts/call_ai.py](scripts/call_ai.py) | AI API 호출 코드 (키는 환경변수에서 읽음) |
