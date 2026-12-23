"""A bare page for testing sign-up and upload from a phone. Not the real app."""
from .store import KEY, URL

PAGE = """<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Slipbridge test</title>
<style>body{font:16px system-ui;max-width:30rem;margin:2rem auto;padding:0 1rem}
input,button{font:inherit;display:block;width:100%;box-sizing:border-box;margin:.4rem 0;padding:.6rem}
pre{white-space:pre-wrap;background:#8882;padding:.8rem}</style>
<h1>Slipbridge test</h1>
<input id="email" type="email" placeholder="Email" autocomplete="email">
<input id="password" type="password" placeholder="New Slipbridge password (not your Stake one)">
<button id="signup">Create account</button><button id="signin">Sign in</button>
<input id="file" type="file" accept=".json,application/json"><button id="upload">Upload Stake archive</button>
<pre id="out">Create an account, confirm the email, then sign in.</pre>
<script>
const URL_="__URL__", KEY="__KEY__", $=id=>document.getElementById(id);
let token="";
const show=x=>$("out").textContent=typeof x==="string"?x:JSON.stringify(x,null,2);
async function auth(path){
  const r=await fetch(URL_+path,{method:"POST",headers:{apikey:KEY,"Content-Type":"application/json"},
    body:JSON.stringify({email:$("email").value,password:$("password").value})});
  return [r.ok, await r.json()];
}
const run=f=>async()=>{show("Working...");try{await f()}catch(e){show("Failed: "+e.message)}};
$("signup").onclick=run(async()=>{const [ok,d]=await auth("/auth/v1/signup");
  show(ok?"Check your email and tap the confirmation link, then come back and sign in.":d.msg||d)});
$("signin").onclick=run(async()=>{const [ok,d]=await auth("/auth/v1/token?grant_type=password");
  token=ok?d.access_token:"";show(ok?"Signed in. Choose your archive file.":d.msg||d.error_description||d)});
$("upload").onclick=run(async()=>{
  if(!token)return show("Sign in first.");
  const file=$("file").files[0]; if(!file)return show("Choose a file first.");
  const body=new FormData(); body.append("file",file);
  const h={Authorization:"Bearer "+token};
  const up=await fetch("/v1/imports/stake",{method:"POST",headers:h,body});
  const imported=await up.json(); if(!up.ok)return show(imported);
  show({imported,summary:await (await fetch("/v1/summary",{headers:h})).json()});
});
</script>""".replace("__URL__", URL).replace("__KEY__", KEY)
