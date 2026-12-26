// Decap CMS GitHub 로그인 콜백 (Cloudflare Pages Function)
// GitHub에서 받은 코드를 토큰으로 바꿔 관리자 화면(Decap CMS)에 전달합니다.
// 필요한 환경변수: GITHUB_CLIENT_ID, GITHUB_CLIENT_SECRET
// 비밀값은 코드에 넣지 않습니다. Cloudflare Pages 환경변수에만 등록하세요.
export async function onRequestGet({ request, env }) {
  const url = new URL(request.url);
  const code = url.searchParams.get("code");
  const state = url.searchParams.get("state");

  const cookie = request.headers.get("Cookie") || "";
  const saved = cookie.match(/decap_oauth_state=([^;]+)/)?.[1];
  if (!code || !state || !saved || state !== saved) {
    return new Response("로그인 확인에 실패했습니다. 관리자 화면에서 다시 시도해 주세요.", { status: 400 });
  }
  if (!env.GITHUB_CLIENT_ID || !env.GITHUB_CLIENT_SECRET) {
    return new Response("GitHub 로그인 환경변수가 설정되지 않았습니다.", { status: 500 });
  }

  const tokenRes = await fetch("https://github.com/login/oauth/access_token", {
    method: "POST",
    headers: { "Content-Type": "application/json", Accept: "application/json" },
    body: JSON.stringify({
      client_id: env.GITHUB_CLIENT_ID,
      client_secret: env.GITHUB_CLIENT_SECRET,
      code,
      redirect_uri: `${url.origin}/api/callback`,
    }),
  });
  const data = await tokenRes.json().catch(() => ({}));
  if (!data.access_token) {
    return new Response("GitHub 토큰을 받지 못했습니다. 관리자 화면에서 다시 시도해 주세요.", { status: 502 });
  }

  // Decap CMS가 기대하는 형식으로 토큰을 부모 창(관리자 화면)에 전달합니다.
  const payload = JSON.stringify({ token: data.access_token, provider: "github" });
  const html = `<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>로그인 중</title></head>
<body><p>로그인 중입니다. 잠시만 기다려 주세요.</p>
<script>
(function () {
  var payload = ${JSON.stringify(payload)};
  function receive(e) {
    window.opener.postMessage("authorization:github:success:" + payload, e.origin);
    window.removeEventListener("message", receive, false);
  }
  window.addEventListener("message", receive, false);
  window.opener.postMessage("authorizing:github", "*");
})();
</script></body></html>`;

  return new Response(html, {
    headers: {
      "Content-Type": "text/html; charset=utf-8",
      "Set-Cookie": "decap_oauth_state=; HttpOnly; Secure; SameSite=Lax; Path=/api; Max-Age=0",
    },
  });
}
