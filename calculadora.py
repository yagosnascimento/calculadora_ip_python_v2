import ipaddress
import tkinter as tk
from tkinter import ttk
from tkinter import scrolledtext

def classificar_ip(ip_str):
    """
    Classifica o IP baseado no primeiro octeto.
    """
    primeiro_octeto = int(ip_str.split('.')[0])
    
    if 1 <= primeiro_octeto <= 127: return 'Classe A'
    elif 128 <= primeiro_octeto <= 191: return 'Classe B'
    elif 192 <= primeiro_octeto <= 223: return 'Classe C'
    elif 224 <= primeiro_octeto <= 239: return 'Classe D (Multicast)'
    elif 240 <= primeiro_octeto <= 255: return 'Classe E (Experimental)'
    else: return 'Desconhecida'

def calcular_subredes_geradas(interface, classe_ip):
    """
    Verifica a classe original do IP e calcula as sub-redes geradas.
    Retorna uma string formatada em vez de imprimir.
    """
    if 'Classe A' in classe_ip: prefixo_base = 8
    elif 'Classe B' in classe_ip: prefixo_base = 16
    elif 'Classe C' in classe_ip: prefixo_base = 24
    else: return ""

    prefixo_atual = interface.network.prefixlen

    if prefixo_atual <= prefixo_base:
        return ""

    ip_puro = str(interface.ip)
    rede_base = ipaddress.IPv4Interface(f"{ip_puro}/{prefixo_base}").network
    subredes = list(rede_base.subnets(new_prefix=prefixo_atual))

    resultado = f"\n=== Lista de Sub-redes (Subnetting) ===\n"
    resultado += f"A máscara /{prefixo_atual} dividiu a {classe_ip} padrão (/{prefixo_base}) em {len(subredes)} sub-redes:\n\n"
    
    limite = 32
    for i, sub in enumerate(subredes[:limite], start=1):
        if sub.prefixlen >= 31:
            primeiro = sub.network_address
            ultimo = sub.broadcast_address if sub.prefixlen == 31 else sub.network_address
        else:
            primeiro = sub.network_address + 1
            ultimo = sub.broadcast_address - 1
            
        marcador = "" if interface.network == sub else ""
        resultado += f"[{i}] Rede: {sub.network_address} | Hosts: {primeiro} a {ultimo} | BC: {sub.broadcast_address}{marcador}\n"

    if len(subredes) > limite:
        resultado += f"\n... e mais {len(subredes) - limite} sub-redes ocultadas para não sobrecarregar a tela.\n"
    
    resultado += "=======================================\n"
    return resultado


def calcular_acao(event=None):
    """
    Captura a entrada, faz os cálculos e atualiza a área de texto.
    """
    entrada_usuario = entry_ip.get()
    
    # Habilita o campo de texto para poder ser alterado e limpa o conteúdo anterior
    text_resultado.config(state=tk.NORMAL)
    text_resultado.delete(1.0, tk.END)
    
    try:
        interface = ipaddress.IPv4Interface(entrada_usuario)
        rede = interface.network
        
        ip = str(interface.ip)
        mascara = str(interface.netmask)
        cidr = f"/{rede.prefixlen}"
        endereco_rede = str(rede.network_address)
        broadcast = str(rede.broadcast_address)
        
        if rede.prefixlen == 32:
            primeiro_host = "N/A (Host único)"
            ultimo_host = "N/A"
            total_hosts = 0
        elif rede.prefixlen == 31:
            primeiro_host = str(rede.network_address)
            ultimo_host = str(rede.broadcast_address)
            total_hosts = 2
        else:
            primeiro_host = str(rede.network_address + 1)
            ultimo_host = str(rede.broadcast_address - 1)
            total_hosts = rede.num_addresses - 2 
        
        classe_ip = classificar_ip(ip)
        
        # Monta o bloco de texto principal
        resultado_txt = (
            f"=== Resultado da Calculadora IP ===\n"
            f"Endereço IP informado: {ip}\n"
            f"Máscara de sub-rede: {mascara}\n"
            f"Prefixo CIDR: {cidr}\n"
            f"Endereço da rede: {endereco_rede}\n"
            f"Endereço de broadcast: {broadcast}\n"
            f"Primeiro IP válido: {primeiro_host}\n"
            f"Último IP válido: {ultimo_host}\n"
            f"Hosts disponíveis: {total_hosts}\n"
            f"Classe do IP: {classe_ip}\n"
            f"===================================\n"
        )
        
        # Concatena com a lista de sub-redes
        resultado_txt += calcular_subredes_geradas(interface, classe_ip)
        
        # Insere na tela
        text_resultado.insert(tk.END, resultado_txt)
        
    except ValueError:
        erro_msg = "[Erro] Formato inválido.\nUse o padrão 'IP/Mascara'\n(Ex: 192.168.1.10/255.255.255.0 ou 192.168.1.10/24)"
        text_resultado.insert(tk.END, erro_msg)
        
    # Bloqueia o campo de texto para o usuário não conseguir digitar nele (apenas leitura)
    text_resultado.config(state=tk.DISABLED)


# ==========================================
# CONSTRUÇÃO DO FRONTEND (INTERFACE GRÁFICA)
# ==========================================

janela = tk.Tk()
janela.title("Calculadora de Sub-redes IPv4 + Subnetting")
janela.geometry("600x550")
janela.resizable(False, False)

fonte_titulo = ("Arial", 14, "bold")
fonte_texto = ("Arial", 11)

# Título
titulo = ttk.Label(janela, text="Calculadora Avançada IPv4", font=fonte_titulo)
titulo.pack(pady=10)

# Instrução
instrucao = ttk.Label(janela, text="Digite o IP e a máscara (decimal ou CIDR):", font=fonte_texto)
instrucao.pack(pady=2)

# Campo de entrada
entry_ip = ttk.Entry(janela, font=fonte_texto, width=35)
entry_ip.pack(pady=5)
# Permite apertar "Enter" para calcular
janela.bind('<Return>', calcular_acao)

# Botão Calcular
botao_calcular = ttk.Button(janela, text="Calcular", command=calcular_acao)
botao_calcular.pack(pady=5)

# Separador
separador = ttk.Separator(janela, orient='horizontal')
separador.pack(fill='x', padx=20, pady=5)

# Área de Texto com Barra de Rolagem (ScrolledText)
frame_texto = tk.Frame(janela)
frame_texto.pack(padx=20, pady=5, fill="both", expand=True)

text_resultado = scrolledtext.ScrolledText(
    frame_texto, 
    wrap=tk.WORD, 
    width=70, 
    height=20, 
    font=("Consolas", 10), 
    bg="#f8f9fa"
)
text_resultado.pack(fill="both", expand=True)

# Mensagem inicial na área de texto
text_resultado.insert(tk.END, "Aguardando entrada...\n\nExemplo para ver as sub-redes:\n192.168.1.10/26")
text_resultado.config(state=tk.DISABLED) # Deixa como leitura apenas

# Inicia o Loop da janela
janela.mainloop()