# Calculadora de Sub-redes IPv4 + Subnetting (Com Interface Gráfica)

Este projeto é uma ferramenta de rede desenvolvida em Python usando a interface gráfica `tkinter`. Ele recebe um endereço IPv4 com sua respectiva máscara de rede (em formato decimal ou CIDR) e calcula informações cruciais da rede, como endereço de rede, broadcast, range de IPs válidos, classe do IP e detalhes de divisão de sub-redes (subnetting).

## Exemplos de Entrada e Saída Esperada

A calculadora aceita duas formas de notação para a máscara de rede: CIDR (ex: `/24`) ou Decimal (ex: `255.255.255.0`).

| Entrada Sugerida | Formato | Resumo da Saída Esperada (Retorno) |
| --- | --- | --- |
| `192.168.1.10/24` | CIDR padrão | Rede: 192.168.1.0, Broadcast: 192.168.1.255, 254 hosts, Classe C. Nenhuma sub-rede gerada (usa máscara padrão da classe). |
| `10.0.0.5/255.255.255.252` | Máscara Decimal | Convertido para /30. Rede: 10.0.0.4, Broadcast: 10.0.0.7, 2 hosts, Classe A. Mostra a lista de sub-redes geradas a partir do /8 original. |
| `172.16.5.100/26` | CIDR Subnetting | Rede: 172.16.5.64, Broadcast: 172.16.5.127, 62 hosts, Classe B. Mostra como o /16 foi dividido em sub-redes /26, destacando onde seu IP está. |
| `192.168.1.10/32` | Host Único | Retorna 0 hosts disponíveis e "N/A" para o primeiro/último IP válido, tratando a exceção matemática de um IP solitário. |
| `192.168.1.300/24` | Inválido | Mensagem de erro informando formato inválido, pois 300 não é um octeto válido em IPv4. |

---

## O Coração do Código: A Biblioteca `ipaddress`

A biblioteca nativa `ipaddress` do Python facilita a manipulação de endereços IP sem que você precise fazer os cálculos binários manualmente.

* **`ipaddress.IPv4Interface('IP/Mascara')`**: Esta é a função principal que você utilizou. Ela cria um objeto de interface que entende tanto o IP específico quanto a rede em que ele está inserido.
* **`.network`**: Extrai o objeto da rede (ex: se você passar `192.168.1.5/24`, ele entende que a rede é `192.168.1.0/24`).
* **`.ip`**: Extrai apenas o endereço IP puro fornecido.
* **`.netmask`**: Retorna a máscara no formato decimal (ex: `255.255.255.0`).
* **`.prefixlen`**: Retorna o tamanho do prefixo CIDR (o número após a barra, ex: `24`).
* **`.subnets(new_prefix=X)`**: Um iterador brilhante que pega uma rede maior e a divide em blocos menores baseados no novo prefixo informado.

---

## Explicação Lógica (Linha por Linha)

### 1. Importações

```python
import ipaddress
import tkinter as tk
from tkinter import ttk
from tkinter import scrolledtext

```

Aqui importamos o módulo `ipaddress` para a lógica de redes e os componentes do `tkinter` para construir a janela, os botões, caixas de entrada e a área de texto rolável (`scrolledtext`).

### 2. Classificação do IP (`classificar_ip`)

```python
def classificar_ip(ip_str):
    primeiro_octeto = int(ip_str.split('.')[0])
    # ... estrutura de ifs ...

```

Esta função define a classe do IP (A, B, C, D ou E). A regra de redes dita que a classe é definida exclusivamente pelo valor do **primeiro octeto** (os números antes do primeiro ponto). O código quebra a string do IP usando `.split('.')`, pega a posição `[0]` (o primeiro bloco), converte para número inteiro e passa por condições estatísticas clássicas da IANA.

### 3. Cálculo de Sub-redes (`calcular_subredes_geradas`)

```python
def calcular_subredes_geradas(interface, classe_ip):
    # ... definição do prefixo base ...

```

A lógica aqui verifica se houve "Subnetting" (pegar uma rede padrão e cortá-la em pedaços menores). Se for um IP Classe C (padrão /24) e o usuário digitar /26, o código reconhece a divisão.

```python
    if prefixo_atual <= prefixo_base:
        return ""

```

Se o prefixo digitado for menor ou igual ao padrão da classe, significa que não houve divisão de sub-rede. A função simplesmente retorna vazio.

```python
    ip_puro = str(interface.ip)
    rede_base = ipaddress.IPv4Interface(f"{ip_puro}/{prefixo_base}").network
    subredes = list(rede_base.subnets(new_prefix=prefixo_atual))

```

Aqui está a mágica. O código recria a "Rede Maior" original usando o IP e o `prefixo_base` da classe. Depois, usa a função `.subnets()` para pedir ao Python: *"Gere todas as sub-redes possíveis cortando essa rede maior com o tamanho do `prefixo_atual`"*.

```python
    for i, sub in enumerate(subredes[:limite], start=1):
        # ... cálculo de hosts e marcadores ...

```

O iterador percorre as sub-redes (limitadas a 32 para não travar o computador e a interface gráfica caso a divisão gere milhões de redes). Ele trata exceções importantes: redes /31 e /32 possuem regras de host diferentes (não perdem 2 IPs para rede/broadcast convencionais). O código também insere um marcador (`<--- A sua rede está aqui`) comparando a rede do laço de repetição com a rede do IP digitado.

### 4. Ação Principal (`calcular_acao`)

```python
def calcular_acao(event=None):
    entrada_usuario = entry_ip.get()

```

Esta função é engatilhada quando o usuário clica no botão "Calcular" ou aperta "Enter". Ela lê o que foi digitado na interface.

```python
    try:
        interface = ipaddress.IPv4Interface(entrada_usuario)
        rede = interface.network

```

O bloco `try/except` é vital. Como dependemos do usuário digitar corretamente, o `ipaddress.IPv4Interface` validará o dado. Se o usuário digitar algo como "abacate/24", a biblioteca gera um erro `ValueError`, que é capturado no final da função para exibir uma mensagem amigável de erro no lugar de "quebrar" o programa.

```python
        if rede.prefixlen == 32:
            # Tratamento de IP único
        elif rede.prefixlen == 31:
            # Tratamento ponto-a-ponto (RFC 3021)
        else:
            primeiro_host = str(rede.network_address + 1)
            ultimo_host = str(rede.broadcast_address - 1)
            total_hosts = rede.num_addresses - 2 

```

Este bloco gerencia a matemática dos endereços utilizáveis. Em regras normais, o total de hosts é calculado usando base 2 através da fórmula:

$$2^{(32 - \text{prefixo})} - 2$$

O "-2" existe porque o primeiro endereço identifica a Rede e o último identifica o Broadcast. O código subtrai esses 2 endereços do total geral de IPs da rede (`rede.num_addresses`). O código inteligentemente contorna as exceções /31 e /32 onde essa regra não se aplica.

```python
        # Monta o bloco de texto principal e insere na tela

```

Todas as variáveis extraídas são formatadas em uma grande string `resultado_txt`. O campo de texto é desbloqueado, o texto antigo apagado, o novo texto é inserido e o campo é novamente bloqueado (apenas leitura).

### 5. Construção do Frontend (`tkinter`)

```python
janela = tk.Tk()
janela.title(...)
# ...
janela.mainloop()

```

Toda interface em `tkinter` começa instanciando a janela principal (`tk.Tk()`) e termina com `.mainloop()`, que é um laço infinito que mantém a tela aberta esperando os cliques do usuário. Os elementos (Labels, Entry, Buttons, ScrolledText) são declarados e empacotados na tela usando o método `.pack()`, que alinha as coisas uma embaixo da outra de forma simples. A função `janela.bind('<Return>', calcular_acao)` conecta a tecla "Enter" do teclado à função principal.