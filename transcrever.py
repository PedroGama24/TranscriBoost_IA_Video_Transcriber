import os
import sys
import argparse
import datetime
import torch
from moviepy.editor import VideoFileClip
from faster_whisper import WhisperModel
import yt_dlp

def formatar_tempo(segundos):
    """
    Converte o tempo em segundos para o formato HH:MM:SS.
    """
    horas, resto = divmod(segundos, 3600)
    minutos, segs = divmod(resto, 60)
    return f"{int(horas):02}:{int(minutos):02}:{int(segs):02}"

def extrair_audio_local(caminho_video, caminho_audio_temp):
    """
    Extrai o áudio de um arquivo de vídeo local e salva em um arquivo temporário.
    """
    print(f"[*] Extraindo áudio do vídeo local: {caminho_video}...")
    try:
        video = VideoFileClip(caminho_video)
        video.audio.write_audiofile(caminho_audio_temp, logger=None)
        video.close()
        print("[+] Áudio extraído com sucesso.")
    except Exception as e:
        print(f"[-] Erro ao extrair áudio do vídeo local: {e}")
        sys.exit(1)

def baixar_audio_youtube(url, caminho_audio_temp):
    """
    Baixa apenas o áudio de um link do YouTube usando yt-dlp.
    """
    print(f"[*] Baixando áudio do YouTube: {url}...")
    
    # Configurações do yt-dlp para baixar o melhor áudio disponível e convertê-lo para wav
    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': caminho_audio_temp, # Salvará como temp_audio_processamento.wav
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'wav',
        }],
        'quiet': True,
        'no_warnings': True
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        print("[+] Áudio do YouTube baixado com sucesso.")
    except Exception as e:
        print(f"[-] Erro ao baixar áudio do YouTube: {e}")
        sys.exit(1)

def transcrever_audio(caminho_audio, idioma="pt", modelo_tamanho="small"):
    """
    Transcreve o áudio usando o motor super rápido faster-whisper.
    """
    # Verifica dinamicamente se a GPU (CUDA) está disponível para otimização máxima
    dispositivo = "cuda" if torch.cuda.is_available() else "cpu"
    # FP16 só é suportado e recomendado na GPU. Na CPU usamos precisão int8
    compute_type = "float16" if dispositivo == "cuda" else "int8"
    
    print(f"[*] Carregando o modelo faster-whisper '{modelo_tamanho}' no dispositivo '{dispositivo.upper()}'...")
    modelo = WhisperModel(modelo_tamanho, device=dispositivo, compute_type=compute_type)
    
    print("[*] Iniciando a transcrição silenciosa e rápida...")
    # O faster-whisper retorna os segmentos como um gerador (lazy processing)
    segmentos, info = modelo.transcribe(caminho_audio, language=idioma)
    
    print(f"[*] Idioma detectado: {info.language} (probabilidade: {info.language_probability:.2f})")
    
    return segmentos

def salvar_transcricao(segmentos, caminho_saida):
    """
    Formata a transcrição consumindo o gerador do faster-whisper e salva em um arquivo de texto.
    """
    print(f"[*] Salvando transcrição formatada em: {caminho_saida}...")
    try:
        with open(caminho_saida, 'w', encoding='utf-8') as f:
            for segmento in segmentos:
                # O faster-whisper usa objetos com atributos start, end e text
                inicio = formatar_tempo(segmento.start)
                fim = formatar_tempo(segmento.end)
                texto = segmento.text.strip()
                
                linha = f"[{inicio} - {fim}] {texto}\n"
                f.write(linha)
                
                # Vamos imprimir no console para o usuário ver o progresso acontecendo em tempo real
                print(linha.strip())
                
        print(f"[+] Arquivo de transcrição salvo com sucesso em: {caminho_saida}")
    except Exception as e:
        print(f"[-] Erro ao salvar o arquivo: {e}")

def limpar_arquivos_temporarios(caminho_arquivo):
    """
    Exclui os possíveis arquivos temporários gerados na execução.
    Pode haver variação de extensão pelo yt-dlp (*.wav, *.*.ext), por segurança limpamos.
    """
    # O yt-dlp pode adicionar a extensão .wav mesmo que já tenhamos fornecido.
    arquivos_para_tentar = [caminho_arquivo, f"{caminho_arquivo}.wav"]
    
    for arquivo in arquivos_para_tentar:
        if os.path.exists(arquivo):
            print(f"[*] Limpando arquivo temporário: {arquivo}")
            try:
                os.remove(arquivo)
                print("[+] Limpeza concluída.")
            except Exception as e:
                print(f"[-] Erro ao remover o arquivo temporário '{arquivo}': {e}")

def main():
    # Criação da Interface CLI do projeto
    parser = argparse.ArgumentParser(
        description="Ferramenta CLI Open-Source e Rápida para Transcrição de Vídeos Locais e YouTube."
    )
    
    # Grupos mutuamente exclusivos (ou passa arquivo ou passa URL)
    grupo = parser.add_mutually_exclusive_group(required=True)
    grupo.add_argument("-f", "--file", help="Caminho para o arquivo de vídeo local (ex: video.mp4)")
    grupo.add_argument("-u", "--url", help="Link completo do vídeo do YouTube")
    
    # Argumento opcional
    parser.add_argument("-m", "--modelo", default="small", choices=["tiny", "base", "small", "medium", "large"], 
                        help="Tamanho do modelo Whisper a ser usado (padrão: small)")
    
    args = parser.parse_args()

    # Definir caminhos e nomes dos arquivos
    caminho_audio_temp = "temp_audio_processamento.wav"
    
    if args.file:
        if not os.path.exists(args.file):
            print(f"[-] Erro: O arquivo de vídeo '{args.file}' não foi encontrado no sistema.")
            sys.exit(1)
        nome_arquivo_base = os.path.splitext(os.path.basename(args.file))[0]
    else:
        nome_arquivo_base = f"youtube_transcricao_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
    caminho_saida_txt = f"{nome_arquivo_base}.txt"
    
    try:
        # 1. Download do YouTube ou Extração do Vídeo Local
        if args.file:
            extrair_audio_local(args.file, caminho_audio_temp)
        elif args.url:
            baixar_audio_youtube(args.url, caminho_audio_temp)
            
        # O yt-dlp pode criar um arquivo com ".wav" ao final do nome que já terminava em ".wav"
        caminho_audio_real = caminho_audio_temp
        if not os.path.exists(caminho_audio_temp) and os.path.exists(caminho_audio_temp + ".wav"):
             caminho_audio_real = caminho_audio_temp + ".wav"

        # 2. Transcrição Ultra-rápida (Faster-Whisper)
        segmentos = transcrever_audio(caminho_audio_real, idioma="pt", modelo_tamanho=args.modelo)
        
        # 3. Formatação e Salvamento do Arquivo .txt
        salvar_transcricao(segmentos, caminho_saida_txt)
        
    finally:
        # 4. Clean up garantido
        limpar_arquivos_temporarios(caminho_audio_temp)

if __name__ == "__main__":
    main()
