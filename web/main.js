let pc;
let dc;
let localStream;

const logEl = document.getElementById("log");
const startBtn = document.getElementById("start");
const stopBtn = document.getElementById("stop");

function log(message, data) {
  const suffix = data ? `\n${JSON.stringify(data, null, 2)}` : "";
  logEl.textContent += `\n${new Date().toLocaleTimeString()} ${message}${suffix}\n`;
  logEl.scrollTop = logEl.scrollHeight;
}

async function getSession() {
  const mode = document.getElementById("mode").value;
  const targetLanguage = document.getElementById("targetLanguage").value;
  const res = await fetch("/session", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ mode, target_language: targetLanguage })
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

async function callBackendTool(name, argumentsObj) {
  const res = await fetch("/tools", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name, arguments: argumentsObj })
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

async function start() {
  const session = await getSession();
  const clientSecret = session.client_secret?.value || session.client_secret;
  if (!clientSecret) throw new Error("No client secret returned from realtime session");

  pc = new RTCPeerConnection();
  pc.ontrack = (event) => {
    const audio = document.createElement("audio");
    audio.autoplay = true;
    audio.srcObject = event.streams[0];
    document.body.appendChild(audio);
  };

  localStream = await navigator.mediaDevices.getUserMedia({ audio: true });
  for (const track of localStream.getTracks()) pc.addTrack(track, localStream);

  dc = pc.createDataChannel("oai-events");
  dc.onopen = () => log("data channel open");
  dc.onmessage = async (event) => {
    const msg = JSON.parse(event.data);
    log(`event: ${msg.type}`, msg);

    // Generic function-call bridge. Adjust event names if API changes.
    if (msg.type?.includes("function_call") && msg.name && msg.arguments) {
      const args = typeof msg.arguments === "string" ? JSON.parse(msg.arguments) : msg.arguments;
      const result = await callBackendTool(msg.name, args);
      dc.send(JSON.stringify({
        type: "conversation.item.create",
        item: {
          type: "function_call_output",
          call_id: msg.call_id,
          output: JSON.stringify(result)
        }
      }));
      dc.send(JSON.stringify({ type: "response.create" }));
    }
  };

  const offer = await pc.createOffer();
  await pc.setLocalDescription(offer);

  const model = session.model || "gpt-realtime-2";
  const sdpRes = await fetch(`https://api.openai.com/v1/realtime?model=${encodeURIComponent(model)}`, {
    method: "POST",
    body: offer.sdp,
    headers: {
      Authorization: `Bearer ${clientSecret}`,
      "Content-Type": "application/sdp"
    }
  });

  const answer = { type: "answer", sdp: await sdpRes.text() };
  await pc.setRemoteDescription(answer);
  startBtn.disabled = true;
  stopBtn.disabled = false;
  log("started");
}

function stop() {
  if (dc) dc.close();
  if (pc) pc.close();
  if (localStream) localStream.getTracks().forEach(t => t.stop());
  startBtn.disabled = false;
  stopBtn.disabled = true;
  log("stopped");
}

startBtn.onclick = () => start().catch(err => log("error", { message: err.message }));
stopBtn.onclick = stop;
