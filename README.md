# TranscriBoost: IA Video Transcriber 🚀

Uma ferramenta CLI Open-Source extremamente rápida em Python para transcrever vídeos (locais ou do YouTube) utilizando Inteligência Artificial, extraindo automaticamente a minutagem exata das falas.

## 🌟 Principais Recursos
- **Super Rápido**: Utiliza o motor `faster-whisper` com otimização em C++ (CTranslate2), transcrevendo até 4 vezes mais rápido que a biblioteca original da OpenAI.
- **Suporte YouTube Automático**: Passando apenas o link da URL o sistema efetua o download otimizado apenas da camada de áudio para poupar seu tempo e banda de internet.
- **Detecção de GPU**: Fallback inteligente. O código tentará rodar via GPU (Nvidia CUDA) com precisão FP16 se disponível, ou utilizará o processador (CPU) em INT8 por padrão.
- **Saída Pronta P/ Uso**: Gera automaticamente o formato amigável de timestamps: `[00:01:25 - 00:01:30] Olá, mundo!`.
- **Modo Sustentável**: Todos os áudios temporários baixados/extraídos são removidos automaticamente do seu HD pelo próprio script na finalização do processo.

---

## 🛠️ Requisitos de Instalação

Para usar o script, você vai precisar do **Python 3.8+** e do utilitário de sistema **FFmpeg**.

### 1) Instale o FFmpeg
O FFmpeg é obrigatório para o core da biblioteca lidar perfeitamente com separação de áudios em vídeos.

- **Windows (como Administrador via PowerShell):**
  ```powershell
  winget install "FFmpeg (Essentials Build)"
  ```
- **Linux (Debian/Ubuntu):**
  ```bash
  sudo apt update && sudo apt install ffmpeg
  ```
- **macOS:**
  ```bash
  brew install ffmpeg
  ```

> ⚠️ Após instalar o FFmpeg em sistemas Windows, pode ser necessário reiniciar completamente sua janela(s) do terminal e a IDE (ex: VS Code) para que as variáveis de ambiente (`PATH`) sejam atualizadas.

### 2) Instale as Dependências Python
Clone o repositório ou baixe os arquivos para o seu computador. Pelo terminal, navegue até a pasta do projeto e instale o arquivo de requirements:

```bash
pip install -r requirements.txt
```

---

## 💻 Como Utilizar (CLI)
Essa ferramenta foi projetada para rodar rápido pelo terminal:

### Opção A) Transcrever Vídeo Local
Identifique seu arquivo usando a flag `-f` ou `--file`:

```bash
python transcrever.py -f "C:/Caminho/Para/Seu/Video.mp4"
```

### Opção B) Transcrever Vídeo do YouTube
Forneça a URL do vídeo usando a flag `-u` ou `--url`:

```bash
python transcrever.py -u "https://www.youtube.com/watch?v=VIDEO_AQUI"
```

### 🧠 Trocando o Tamanho do Modelo de Inteligência Artificial
A ferramenta vai baixando de forma transparente os modelos que você solicitar sob demanda. O padrão para ótimo custo e benefício de velocidade x precisão é o modelo `small` (usado caso não seja passado argumento nenhum). 
Mas você pode exigir modelos menores e incrivelmente rápidos ou modelos maiores e cirurgicamente precisos usando a tag `-m` ou `--modelo` (`tiny`, `base`, `small`, `medium` ou `large`):

```bash
python transcrever.py -f video.mp4 -m base
```

---

## 📜 Formato de Saída
Um arquivo de texto `(.txt)` final será gerado no mesmo diretório em que está abrindo o terminal. Para vídeos locais, ele acompanhará o nome original do vídeo. Já para transcrições do YouTube, o nome será formatado com a marcação de tempo atual, por exemplo: `youtube_transcricao_20241029_153022.txt`.

**Exemplo do Arquivo de Texto Resultante:**
```
[00:00:00 - 00:00:04] Bem-vindos ao nosso mais novo podcast!
[00:00:04 - 00:00:10] Hoje nós vamos demonstrar o estado da arte das redes neurais...
```

---

## 🤝 Contribuições
Sinta-se livre para dar um **Fork** no projeto, sugerir novas features abrindo uma **Issue** ou mandando os clássicos **Pull Requests**. Seu engajamento com Open-Source ajuda todos nós!

Feito com ☕ e Python.
