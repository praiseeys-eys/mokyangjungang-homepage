# 목양중앙교회 홈페이지 + 관리자 화면 패키지

지금 디자인 그대로, 내용만 직접 고칠 수 있는 홈페이지입니다.
관리자 화면에서 예배 시간·공지·사진·영상 주소를 고치고 **게시**를 누르면 홈페이지에 반영됩니다. 유지비는 무료입니다.

## 들어 있는 파일

| 파일 | 설명 |
|---|---|
| `index.html` | 홈페이지 본문 (디자인 + 기본 내용 포함) |
| `data/content.json` | 관리자 화면에서 고치는 내용 (예배 시간, 교회 소개, 공지 등) |
| `admin/index.html`, `admin/config.yml` | 관리자 화면 (Decap CMS) |
| `images/` | 관리자 화면에서 올린 사진이 저장되는 폴더 |
| `functions/api/auth.js`, `functions/api/callback.js` | GitHub 로그인 중계 (Cloudflare Pages Functions) |

---

## 처음 한 번만 하는 설정

계정은 엄용숙님이 직접 만드셔야 합니다. 비밀번호와 비밀값은 누구에게도 보내지 마세요.

### 1단계. GitHub 저장소 만들기

1. https://github.com 에서 계정을 만듭니다 (이미 있으면 로그인).
2. 오른쪽 위 **+ → New repository**를 누릅니다.
3. Repository name에 예: `mokyang-homepage`라고 적고, **Public**으로 두고 **Create repository**를 누릅니다.
4. 만들어진 저장소에서 **Add file → Upload files**를 눌러, 이 패키지 안의 파일과 폴더를 **전부** 끌어다 놓습니다.
   - `index.html`, `data`, `admin`, `images`, `functions`, `README.md`가 저장소 첫 화면에 보여야 합니다.
   - 압축 파일(zip) 자체를 올리면 안 됩니다. 압축을 풀어 안의 내용을 올리세요.
5. 아래 **Commit changes**를 눌러 저장합니다.

### 2단계. 관리자 설정에 저장소 이름 적기

1. 저장소에서 `admin/config.yml` 파일을 열고 연필 모양(수정) 버튼을 누릅니다.
2. `repo: 사용자명/저장소이름` 줄을 실제 이름으로 바꿉니다.
   - 예: GitHub 아이디가 `mokyang`이고 저장소가 `mokyang-homepage`이면 `repo: mokyang/mokyang-homepage`
3. `base_url: https://example.pages.dev` 줄은 3단계에서 받은 실제 홈페이지 주소로 바꿉니다 (3단계 뒤에 돌아와서 고쳐도 됩니다).
4. **Commit changes**로 저장합니다.

### 3단계. Cloudflare Pages에 연결하기 (무료 호스팅)

1. https://dash.cloudflare.com 에서 계정을 만듭니다.
2. 왼쪽 메뉴 **Workers & Pages → Create → Pages → Connect to Git**을 누릅니다.
3. GitHub 계정을 연결하고, 1단계에서 만든 저장소를 고릅니다.
4. 설정 화면에서:
   - Production branch: `main`
   - Framework preset: `None`
   - Build command: 비워 둡니다
   - Build output directory: `/` (또는 비워 둡니다)
5. **Save and Deploy**를 누르면 잠시 뒤 `https://저장소이름.pages.dev` 같은 주소가 생깁니다. 이게 교회 홈페이지 주소입니다.
6. 이 주소를 2단계의 `base_url`에 적어 저장합니다. 저장하면 홈페이지가 자동으로 다시 배포됩니다.

### 4단계. 관리자 로그인용 GitHub OAuth 앱 만들기

관리자 화면 로그인을 위해 한 번만 등록합니다.

1. GitHub에서 **Settings → Developer settings → OAuth Apps → New OAuth App**으로 갑니다.
   (주소: https://github.com/settings/developers )
2. 입력합니다.
   - Application name: `목양중앙교회 홈페이지 관리자`
   - Homepage URL: 3단계에서 받은 홈페이지 주소 (예: `https://mokyang-homepage.pages.dev`)
   - Authorization callback URL: 홈페이지 주소 뒤에 `/api/callback`을 붙인 것
     (예: `https://mokyang-homepage.pages.dev/api/callback`)
3. **Register application**을 누릅니다.
4. 화면에 나오는 **Client ID**를 복사해 둡니다.
5. **Generate a new client secret**을 눌러 **Client secret**을 만들고 복사해 둡니다.
   - 이 비밀값은 이 화면을 벗어나면 다시 볼 수 없습니다. 메모해 두되, 채팅이나 파일에 적어 보내지 마세요.

### 5단계. Cloudflare에 비밀값 등록하기

1. Cloudflare 대시보드에서 만든 Pages 프로젝트 → **Settings → Environment variables**로 갑니다.
2. Production 환경에 두 개를 추가합니다.
   - `GITHUB_CLIENT_ID` = 4단계의 Client ID
   - `GITHUB_CLIENT_SECRET` = 4단계의 Client secret
3. 저장한 뒤, **Deployments**에서 가장 최근 배포의 **… → Retry deployment**를 눌러 다시 배포합니다.
   (환경변수는 다시 배포해야 적용됩니다.)

---

## 평소 사용법 (내용 고치기)

1. 홈페이지 주소 뒤에 `/admin`을 붙여 엽니다. 예: `https://mokyang-homepage.pages.dev/admin`
2. **Login with GitHub**를 눌러 로그인합니다.
3. **홈페이지 내용 → 홈페이지 문구 수정**을 엽니다.
4. 예배 시간, 공지, 교회 소개 등을 고칩니다.
   - **목회자 사진**: 사진 칸에서 이미지를 올리면 홈페이지에 바로 들어갑니다.
   - **소개 영상**: 영상을 유튜브에 먼저 올리고, 그 영상 주소를 붙여 넣으면 홈페이지에서 바로 재생됩니다.
5. 오른쪽 위 **Publish(게시)**를 누르면 1~2분 뒤 홈페이지에 반영됩니다.

## 알아 두실 점

- 내용을 고치는 권한은 GitHub 저장소에 쓸 수 있는 계정만 가집니다. 다른 분과 함께 고치려면 GitHub 저장소 **Settings → Collaborators**에서 그분 계정을 초대하세요.
- 디자인 자체(색상·배치)를 바꾸는 일은 이 관리자 화면으로 되지 않습니다. 그럴 때는 뮤즈에게 말씀해 주세요.
- 나중에 교회 도메인(예: `mokyang.or.kr`)을 사면 Cloudflare Pages 프로젝트의 **Custom domains**에서 연결할 수 있습니다. 도메인을 연결한 뒤에는 `admin/config.yml`의 `base_url`과 GitHub OAuth 앱의 Homepage URL·callback URL도 새 주소로 바꿔 주세요.
- `data/content.json`을 불러오지 못해도 홈페이지에는 기본 내용이 그대로 보입니다.
