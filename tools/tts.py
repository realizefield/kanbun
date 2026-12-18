import json, urllib.request, urllib.parse, sys
S = json.load(open("/tmp/kgen/voice.json", encoding="utf-8"))
SPK = 2
for k, text in S.items():
    q = urllib.request.urlopen(urllib.request.Request("http://localhost:50021/audio_query?" + urllib.parse.urlencode({"text": text, "speaker": SPK}), method="POST")).read()
    qj = json.loads(q); qj["speedScale"] = 1.0; qj["outputSamplingRate"] = 24000
    wav = urllib.request.urlopen(urllib.request.Request(f"http://localhost:50021/synthesis?speaker={SPK}", data=json.dumps(qj).encode(), headers={"Content-Type": "application/json"})).read()
    open(f"/mnt/project-files/kanbun-lessons/audio/kanbun-{int(k):02d}.wav", "wb").write(wav)
    print(k, len(wav), qj["kana"][:80])
