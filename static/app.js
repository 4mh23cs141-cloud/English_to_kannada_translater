const sourceLanguage = document.querySelector("#source-language");
const targetLanguage = document.querySelector("#target-language");
const sourceText = document.querySelector("#source-text");
const output = document.querySelector("#translation-output");
const translateButton = document.querySelector("#translate-button");
const translateButtonLabel = document.querySelector("#translate-button-label");
const statusMessage = document.querySelector("#status-message");
const resultHint = document.querySelector("#result-hint");
const copyButton = document.querySelector("#copy-button");
const playButton = document.querySelector("#play-button");
const downloadButton = document.querySelector("#download-button");
const audioPlayer = document.querySelector("#audio-player");
const charCount = document.querySelector("#char-count");
let translatedText = "";
let audioUrl = "";

function selectedLanguage(select) {
  return window.LINGUA_LANGUAGES[select.value];
}

function updateLanguageLabels() {
  document.querySelector("#source-name").textContent = selectedLanguage(sourceLanguage).name;
  document.querySelector("#target-name").textContent = selectedLanguage(targetLanguage).name;
  clearTranslation();
}

function clearTranslation() {
  translatedText = "";
  output.textContent = "Your translation will find its way here.";
  resultHint.textContent = "Ready when you are";
  copyButton.disabled = true;
  playButton.disabled = true;
  downloadButton.disabled = true;
  if (audioUrl) URL.revokeObjectURL(audioUrl);
  audioUrl = "";
  audioPlayer.removeAttribute("src");
}

function setStatus(message, isError = false) {
  statusMessage.textContent = message;
  statusMessage.classList.toggle("error-message", isError);
}

sourceText.addEventListener("input", () => {
  charCount.textContent = `${sourceText.value.length} / 500`;
  clearTranslation();
  setStatus("Your text stays yours. Translation needs an internet connection.");
});
sourceLanguage.addEventListener("change", updateLanguageLabels);
targetLanguage.addEventListener("change", updateLanguageLabels);

document.querySelector("#swap-button").addEventListener("click", () => {
  const previousSource = sourceLanguage.value;
  sourceLanguage.value = targetLanguage.value;
  targetLanguage.value = previousSource;
  const previousText = sourceText.value;
  sourceText.value = translatedText;
  charCount.textContent = `${sourceText.value.length} / 500`;
  updateLanguageLabels();
  output.textContent = previousText || "Your translation will find its way here.";
  translatedText = previousText;
  copyButton.disabled = !translatedText;
  playButton.disabled = !translatedText;
  downloadButton.disabled = !translatedText;
});

translateButton.addEventListener("click", async () => {
  const text = sourceText.value.trim();
  if (!text) {
    setStatus("Add a few words first, then translate.", true);
    sourceText.focus();
    return;
  }
  if (sourceLanguage.value === targetLanguage.value) {
    setStatus("Choose two different languages to translate.", true);
    return;
  }

  translateButton.disabled = true;
  translateButtonLabel.textContent = "Translating…";
  setStatus("Finding the right words…");
  clearTranslation();

  try {
    const response = await fetch("/api/translate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text, source: sourceLanguage.value, target: targetLanguage.value }),
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || "Translation failed.");

    translatedText = result.translation;
    output.textContent = translatedText;
    resultHint.textContent = "Translation ready";
    copyButton.disabled = false;
    playButton.disabled = false;
    downloadButton.disabled = false;
    setStatus("Done. Give it a listen, or save the voice as an MP3.");
  } catch (error) {
    setStatus(error.message || "Could not translate. Please try again.", true);
  } finally {
    translateButton.disabled = false;
    translateButtonLabel.textContent = "Translate";
  }
});

copyButton.addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(translatedText);
    setStatus("Translation copied to your clipboard.");
  } catch {
    setStatus("Clipboard access is unavailable in this browser.", true);
  }
});

document.querySelector("#clear-button").addEventListener("click", () => {
  sourceText.value = "";
  charCount.textContent = "0 / 500";
  clearTranslation();
  setStatus("Ready for a new translation.");
  sourceText.focus();
});

async function getAudio() {
  if (audioUrl) return audioUrl;
  const response = await fetch("/api/speech", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text: translatedText, language: targetLanguage.value }),
  });
  if (!response.ok) {
    const result = await response.json();
    throw new Error(result.error || "Could not create the voice.");
  }
  audioUrl = URL.createObjectURL(await response.blob());
  audioPlayer.src = audioUrl;
  return audioUrl;
}

async function withVoice(button, action) {
  if (!translatedText) return;
  button.disabled = true;
  setStatus("Creating your audio…");
  try {
    const url = await getAudio();
    await action(url);
    setStatus("Your voice is ready.");
  } catch (error) {
    setStatus(error.message || "Could not create the voice. Please try again.", true);
  } finally {
    button.disabled = false;
  }
}

playButton.addEventListener("click", () => withVoice(playButton, async () => {
  await audioPlayer.play();
}));

downloadButton.addEventListener("click", () => withVoice(downloadButton, async (url) => {
  const link = document.createElement("a");
  link.href = url;
  link.download = `translation-${targetLanguage.value.toLowerCase().replace("-", "_")}.mp3`;
  document.body.append(link);
  link.click();
  link.remove();
}));
