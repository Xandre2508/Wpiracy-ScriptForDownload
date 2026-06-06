import subprocess
import time
from playwright.sync_api import sync_playwright

# 1. Variáveis de Configuração
INICIO = 79080
FIM = 79081
URL_BASE = 'https://animesdigital.org/video/a/'  # Base da URL, o número do episódio será adicionado no loop

def iniciar_automacao():
    print("Iniciando motor Playwright...")
    
    with sync_playwright() as p:
        # headless=False: O navegador vai abrir para tu poderes interagir
        browser = p.chromium.launch(headless=True)
        
        # 2. Laço de repetição (O loop sequencial)
        for numero in range(INICIO, FIM + 1):
            url_alvo = f"{URL_BASE}{numero}/"
            print(f"\n[+] Acessando Rota: {url_alvo}")
            
            page = browser.new_page()
            link_m3u8 = [] # Lista para guardar o link capturado
            
            # 3. O Ouvinte de Rede
            def escutar_rede(request):
                # Assim que o fluxo de vídeo passar pela rede, guardamos o link
                if ".m3u8" in request.url:
                    print("    -> Link HLS (.m3u8) detetado!")
                    link_m3u8.append(request.url)

            # Acopla o ouvinte à página atual
            page.on("request", escutar_rede)
            
            # Acede ao site
            page.goto(url_alvo)
            
            # =========================================================
            # ATENÇÃO: ZONA DE INTERAÇÃO
            # Tens 10 segundos para clicar fisicamente no botão de "Play"
            # do vídeo na janela do navegador que se abrir, caso o vídeo 
            # não arranque sozinho. É esse clique que gera o link na rede.
            # =========================================================
            time.sleep(10) 
            
            # 4. Aciona o yt-dlp via subprocesso
            if link_m3u8:
                url_real = link_m3u8[0]
                nome_saida = f"Episodio_{numero}.%(ext)s"
                
                print(f"    -> Iniciando yt-dlp para o episódio {numero}...")
                
                # A CORREÇÃO: Blindamos a URL e o Nome com aspas duplas 
                # para que o Windows ignore símbolos como o '&'
                comando_terminal = f'python -m yt_dlp -o "{nome_saida}" "{url_real}"'
                
                # Executamos usando o shell do Windows
                subprocess.run(comando_terminal, shell=True)
            else:
                print("    -> Falha: Nenhum link .m3u8 capturado. O tempo esgotou ou não houve clique no play.")
                
            # Fecha a aba atual para limpar a memória antes do próximo episódio
            page.close()
            
        # Fecha o navegador no fim de todos os episódios
        browser.close()
        print("\nProcesso em lote finalizado!")

if __name__ == "__main__":
    iniciar_automacao()