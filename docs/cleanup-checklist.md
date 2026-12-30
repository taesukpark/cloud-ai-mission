# 클라우드 자원 점검 및 정리 체크리스트

- 리전: 서울 (ap-northeast-2)
- 정리한 날짜: 2026-12-30 (한국 시간)
- 시각 표기: UTC (한국 시간은 UTC + 9시간)

## 1. 자원 목록

| 자원 | 식별자 | 생성 시각 | 과금 시작 시점 | 정리 후 조회 결과 |
| --- | --- | --- | --- | --- |
| EC2 인스턴스 | i-0728fb6b829299b75 | 2026-12-29T19:01:59+00:00 | 실행 중(running)이 된 때 | 종료됨 (`terminated`) |
| 키페어 | key-05a91cdbc1913de2a / mission3-1-key | 2026-12-29T18:49:40+00:00 | 해당없음 (요금 없음) | 목록 개수 0 |
| EBS 볼륨 | vol-01c1cbbaed44c929c | 2026-12-29T19:02:00+00:00 | 볼륨이 만들어진 때 | 목록 개수 0 |
| 보안 그룹 | sg-0444b0f6af13e65ce / mission3-1-web | 해당없음 | 해당없음 (요금 없음) | 목록에 `mission3-1-web`이 없음 (`default`만 남음) |
| 공인 IPv4 주소 | 54.117.132.106 | 해당없음 | 주소를 할당받은 때 | 인스턴스가 종료됨 (`terminated`) |

- 공인 IPv4는 보너스 과제에서 중지 후 다시 시작한 뒤의 값이다. 처음 주소는 [run-log.md](run-log.md)에 있다.
- 추가 기록: 처음 만든 인스턴스 `i-00212b05ffd9540fa`(생성 시각 2026-12-29T17:46:05+00:00)는 키 파일을 찾지 못해 종료했다. 이때 쓰던 키페어도 삭제하고 새로 만들었다.

다시 시작한 뒤의 공인 IPv4:

```console
~ $ aws ec2 describe-instances --no-cli-pager --region ap-northeast-2 --output table --query Reservations[].Instances[].[InstanceId,State.Name,LaunchTime,PublicIpAddress,PrivateIpAddress]
---------------------------------------------------------------------------------------------------
|                                        DescribeInstances                                        |
+---------------------+----------+-----------------------------+-----------------+----------------+
|  i-0728fb6b829299b75|  running |  2026-12-29T21:21:59+00:00  |  54.117.132.106 |  172.31.36.84  |
+---------------------+----------+-----------------------------+-----------------+----------------+
```

### 목록에 넣은 기준

**이번 실습 때문에 새로 생겼고, 정리했는지 확인해야 하는 AWS 자원**을 넣었다. 인스턴스 ID, 이름(`mission3-1`), 생성 시각으로 이번에 만든 것인지 구별했다.

| 목록에 넣지 않은 것 | 넣지 않은 이유 |
| --- | --- |
| `default` 보안 그룹, 기본 VPC와 서브넷 | 계정에 처음부터 있던 것이다 |
| IAM 사용자 `mission-user`, 예산 알림 | 실습용 서버 자원이 아니라 계정 설정이고, 실습 뒤에도 남겨 둔다 |
| CloudShell, CloudTrail 이벤트 기록 | AWS가 제공하는 도구와 자동 기록이며, 정리할 대상이 아니다 |
| Nginx, `index.html`, `call_ai.py` | 서버의 디스크 안에 있어 볼륨이 삭제되면 함께 사라진다 |
| 사설 IP 주소 | 인스턴스에 딸린 값이라 따로 정리하거나 요금을 확인할 것이 없다 |

같은 기준을 쓰면, 고정 공인 IP(탄력적 IP)나 스냅샷을 만들었을 때 그것도 목록에 넣어야 한다.

## 2. 정리 순서

- [x] 인스턴스 종료(terminate)
- [x] 인스턴스 상태가 종료됨(terminated)인지 확인
- [x] EBS 볼륨이 함께 삭제됐는지 확인
- [x] 보안 그룹 삭제
- [x] AWS에 등록된 키페어 삭제
- [x] 내 컴퓨터의 키 파일 삭제

### 직접 삭제한 것과 함께 정리된 것

| 자원 | 생성 | 정리 | 어떤 조작의 결과인가 |
| --- | --- | --- | --- |
| EC2 인스턴스 | 직접 | 직접 | 인스턴스 종료 (`TerminateInstances`) |
| EBS 볼륨 | 부수 | 부수 | 인스턴스 종료 → 함께 삭제됨 (목록 개수 0으로 확인) |
| 공인 IPv4 주소 | 부수 | 부수 | 인스턴스 종료 → AWS에 반납됨 |
| 보안 그룹 | 직접 | 직접 | 보안 그룹 삭제 |
| 키페어 | 직접 | 직접 | 키 페어 삭제 |
| 내 컴퓨터의 키 파일 | 부수 | 직접 | `Remove-Item`으로 삭제 (키페어를 지워도 남아 있어 따로 지움) |

부수적으로 생긴 자원이라도 항상 저절로 정리되는 것은 아니다. 키 파일은 직접 지워야 했고, 볼륨도 정말 지워졌는지 다시 조회했다.

## 3. 정리 후 다시 조회한 결과

```console
~ $ aws ec2 describe-instances --no-cli-pager --region ap-northeast-2 --output table --query Reservations[].Instances[].[InstanceId,State.Name]
---------------------------------------
|          DescribeInstances          |
+----------------------+--------------+
|  i-0728fb6b829299b75 |  terminated  |
+----------------------+--------------+
~ $ aws ec2 describe-volumes --no-cli-pager --region ap-northeast-2 --query 'length(Volumes)'
0
~ $ aws ec2 describe-key-pairs --no-cli-pager --region ap-northeast-2 --query 'length(KeyPairs)'
0
~ $ aws ec2 describe-security-groups --no-cli-pager --region ap-northeast-2 --output text --query SecurityGroups[].GroupName
default
```

남아 있는 `default`는 계정에 처음부터 있던 기본 보안 그룹이다.

내 컴퓨터의 키 파일:

```console
PS C:\Users\사용자명> Test-Path $HOME\.ssh\mission3-1-key.pem
False
```

## 4. CloudTrail 이벤트

| 이벤트 | 시각 | 사용자 | 인스턴스 ID |
| --- | --- | --- | --- |
| RunInstances (생성) | 2026-12-29T19:01:59+00:00 | mission-user | i-0728fb6b829299b75 |
| TerminateInstances (종료) | 2026-12-29T21:27:18+00:00 | mission-user | i-0728fb6b829299b75 |

```console
~ $ aws cloudtrail lookup-events --no-cli-pager --region ap-northeast-2 --output table --lookup-attributes AttributeKey=ResourceName,AttributeValue=i-0728fb6b829299b75 --query Events[].[EventName,EventTime,Username]
---------------------------------------------------------------------
|                           LookupEvents                            |
+---------------------+-----------------------------+---------------+
|  TerminateInstances |  2026-12-29T21:27:18+00:00  |  mission-user |
|  StartInstances     |  2026-12-29T21:21:59+00:00  |  mission-user |
|  StopInstances      |  2026-12-29T21:17:11+00:00  |  mission-user |
|  RunInstances       |  2026-12-29T19:01:59+00:00  |  mission-user |
+---------------------+-----------------------------+---------------+
```

`StopInstances`와 `StartInstances`는 보너스 과제에서 껐다가 다시 켠 기록이다.

## 5. 비용

| 자원 | 비용 발생 여부 | 이유 (자신의 말로) | 확인한 공식 페이지 |
| --- | --- | --- | --- |
| EC2 인스턴스 | 발생 | 서버가 실행 중인 시간만큼 나온다. 보너스에서 중지했던 동안에는 나오지 않고, 종료하면서 끝났다. | https://aws.amazon.com/ec2/pricing/on-demand/ |
| 키페어 | 없음 | 접속할 사람을 확인하는 열쇠일 뿐, 서버나 저장 공간을 빌리는 것이 아니다. | 요금표에 항목 없음 |
| EBS 볼륨 | 발생 | 8GiB 공간을 빌린 기간만큼 나온다. 서버를 중지해도 계속 나오고, 볼륨이 삭제되어야 끝난다. | https://aws.amazon.com/ebs/pricing/ |
| 보안 그룹 | 없음 | 접속을 허용하는 규칙이라 만들어 두어도 요금이 없다. | 요금표에 항목 없음 |
| 공인 IPv4 주소 | 발생 | 주소를 받은 때부터 반납할 때까지 시간당 나온다. 중지했을 때 반납되어 `None`으로 표시됐다. | https://aws.amazon.com/vpc/pricing/ |

### 과금 시작 시점이 자원마다 다른 이유

요금은 AWS에서 **무엇을 빌리는가**에 따라 정해지기 때문이다.

- 인스턴스는 계산하는 능력을 빌리는 것이라, 실행 중일 때만 요금이 나온다.
- 볼륨은 저장 공간을 빌리는 것이다. 서버가 꺼져 있어도 공간을 차지하므로, 만들어진 때부터 지울 때까지 나온다.
- 공인 IPv4는 주소를 빌리는 것이라, 할당받은 때부터 반납할 때까지 나온다.
- 키페어와 보안 그룹은 빌리는 것이 아니라 설정이므로 요금이 없다.

그래서 서버를 중지하면 인스턴스와 공인 IPv4 요금은 멈추지만, 볼륨 요금은 계속 나온다.

### 사용 시간으로 계산한 비용

| 구간 (UTC) | 시간 |
| --- | --- |
| 생성(19:01:59) ~ 중지(21:17:11) | 2시간 15분 12초 |
| 다시 시작(21:21:59) ~ 종료(21:27:18) | 5분 19초 |
| 합계 | 약 2.34시간 |

- 서버와 공인 IPv4: (0.013 + 0.005) × 2.34 = 약 0.042달러
- 처음 만든 인스턴스도 1시간 남짓 켜 두었으므로, 두 대를 합치면 약 0.07달러 이하로 계산된다. 볼륨 요금은 별도이며 1센트 미만이다.
- 결제 화면에서 확인한 금액 또는 크레딧: 청구서 기준 USD 0.00 (2026-12-30 확인, 요금이 늦게 반영되어 실습 비용은 아직 포함되지 않았을 수 있음)

