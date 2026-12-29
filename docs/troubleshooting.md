# 오류와 조치 기록

실습하면서 직접 겪은 오류를 일어난 순서대로 적었다.

## 1. GitHub push 거절

- **상황:** 수정한 README를 GitHub에 올리려고 했다.

```console
! [rejected]        main -> main (non-fast-forward)
error: failed to push some refs to 'https://github.com/taesukpark/cloud-ai-mission.git'
```

- **원인:** GitHub에만 있는 변경을 내 컴퓨터에 받지 않았다. 메시지의 `non-fast-forward`가 단서였다.
- **조치:** GitHub의 변경을 받아 합친 뒤 다시 push했다.

## 2. IAM 화면이 열리지 않음

- **상황:** 루트로 로그인해 보안 자격 증명 화면을 열려고 했다.
- **메시지:** `미국 (버지니아 북부) 리전 제한됨`
- **원인:** IAM은 글로벌 서비스라 us-east-1을 사용하는데, 콘솔에 표시할 리전에서 빠져 있었다.
- **조치:** 통합 설정의 계정 설정에서 us-east-1을 표시하도록 바꾼 뒤 IAM 화면이 열렸다.

## 3. CloudShell에서 명령의 첫 글자가 사라짐

- **상황:** 조회 결과가 `(END)` 화면으로 열린 상태에서 다음 명령을 붙여 넣었다.

```console
--filters: No such file or directory  (press RETURN)
bash: xport: command not found
```

- **원인:** 결과 보기 화면(less)이 열려 있어 `export`의 첫 글자를 보기 화면이 가져갔다.
- **조치:** `Ctrl + C`로 `$`가 보이는 상태로 돌아왔다. 이후에는 보기 화면을 열지 않는 `--no-cli-pager`를 붙여 조회했다.

## 4. 두 명령이 한 줄로 합쳐짐

- **상황:** 입력 줄에 `export`가 남아 있는데 새 명령을 붙여 넣었다.

```console
bash: export: `describe-volumes': not a valid identifier
bash: export: `--no-cli-pager': not a valid identifier
```

- **원인:** 앞의 `export`와 새 명령이 한 줄로 실행되었다.
- **조치:** CloudShell을 다시 연 뒤, 줄이 비어 있는지 확인하고 한 줄씩 실행했다.

## 5. 키 파일을 찾지 못함

- **상황:** SSH 접속 전에 키 파일이 있는지 확인했다.

```console
경로는 존재하지 않으므로 찾을 수 없습니다.
위치 줄:1 문자:1
+ dir $HOME\.ssh
```

- **원인:** 나중에 확인하니 키 파일이 `.ssh`라는 이름의 파일로 있었다. `Mode`가 폴더를 뜻하는 `d`가 아니라 `-a----`였고, 크기가 1674로 키 파일과 같았다. `.ssh` 폴더가 없는 상태에서 옮겨 이름이 바뀐 것으로 보인다.
- **조치:** 처음에는 키를 잃어버린 것으로 보고 인스턴스를 종료한 뒤 키페어와 인스턴스를 새로 만들었다. 새 키는 `.ssh` 폴더에 있는지 확인한 다음에 인스턴스를 만들었다.
- **배운 점:** 키 파일은 한 번만 받을 수 있으므로, 서버를 만들기 전에 파일이 정해 둔 위치에 있는지 먼저 확인해야 한다. 또 파일이 보이지 않는다고 바로 서버를 지우지 말고, 이름이 바뀌었거나 다른 곳에 있는지 먼저 찾아봐야 한다.

## 6. 키 파일의 권한이 넓음

- **상황:** `icacls`로 키 파일의 권한을 확인했다.

```console
NT AUTHORITY\SYSTEM:(F)
BUILTIN\Administrators:(F)
[컴퓨터]\사용자명:(F)
```

- **원인:** 나 외에 SYSTEM과 Administrators에도 모든 권한 `(F)`이 있었다.
- **조치:** 상속과 두 항목을 제거하고 나에게 읽기 권한 `(R)`만 주었다.

조치 후 결과:

```console
C:\Users\사용자명\.ssh\mission3-1-key.pem [컴퓨터]\사용자명:(R)
```

## 7. 서버 안에서 키 파일을 찾을 수 없음

- **상황:** 이미 서버에 접속한 창에서 SSH 접속 명령을 한 번 더 실행했다.

```console
Warning: Identity file /home/ubuntu.sshmission3-1-key.pem not accessible: No such file or directory.
```

- **원인:** 경로가 `/home/ubuntu`로 시작하는 것을 보고, 내 컴퓨터가 아닌 서버에서 실행했음을 알았다. 키 파일은 내 컴퓨터에만 있다.
- **조치:** 이미 접속된 상태였으므로 접속 명령 없이 다음 작업을 진행했다.

## 8. Gemini API 응답 시간 초과

- **상황:** 서버 안에서 Gemini API를 처음 호출했다.

```console
TimeoutError: The read operation timed out
```

- **원인:** 연결은 됐지만 60초 안에 응답이 오지 않았다. 인증 오류였다면 401이나 403 같은 상태 코드가 나왔을 것이다.
- **조치:** 기다리는 시간을 60초에서 180초로 늘리고 다시 실행했다.

조치 후 결과:

```console
상태 코드: 200
```

## 9. 껐다 켰는데 공인 IP와 시작 시각이 그대로임

- **상황:** 보너스 과제에서 인스턴스를 껐다 켰다고 생각했는데 공인 IP가 `13.124.2.51`로 같았다.
- **단서:** `LaunchTime`이 처음 만든 `2026-12-29T19:01:59`에서 바뀌지 않았고, CloudTrail에도 그 시간의 `StopInstances` 기록이 없었다.
- **원인:** 인스턴스가 중지된 적이 없었다. 메모리의 파일은 사라졌으므로 재부팅된 것으로 보인다.
- **조치:** 상태가 `stopped`이고 공인 IP가 `None`인 것을 확인한 뒤 다시 시작했다. 이번에는 공인 IP와 `LaunchTime`이 모두 바뀌었다.

## 10. 내 컴퓨터의 키 파일이 삭제되지 않음

- **상황:** 자원을 정리하면서 키 파일을 지우려고 했다.

```console
Remove-Item : C:\Users\사용자명\.ssh\mission3-1-key.pem 항목을 제거할 수 없습니다. 경로에 대한 액세스가 거부되었습니다.
```

- **원인:** 6번에서 나에게 읽기 권한만 남겨 두어 삭제할 수 없었다.
- **조치:** `icacls`로 내 권한을 `(F)`로 바꾼 뒤 삭제했다.

조치 후 결과:

```console
PS C:\Users\사용자명> Test-Path $HOME\.ssh\mission3-1-key.pem
False
```
