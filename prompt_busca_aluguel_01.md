#prompts para criação do app de análise de alugueis

prompt = """

Eu quero criar um projeto para análise de possiveis locais para locação. Quero as seguintes funções:
Quero um banco de dados mysql simples com os campos de ID, link_acesso, local, area, valor_aluguel, valor_condominio, valor_iptu, valor_pacote (soma do valor do aluguel, condominio e iptu), distancia_local_desejado.

distancia_local_desejado será uma variavel calculada;
local_desejado será uma variavel dada pelo usuario. Para inicio considere "Myralys Pharma", coordenadas: "-23.583387389392286, -46.684118244028724".
Eu vou providenciar o link do local e você ira inseri-lo no banco de dados. Não insira caso o link já existe, quando isso acontecer, diga que já existe e retorne as informações sobre esse link.

Link modelo: https://www.vivareal.com.br/imovel/apartamento-1-quartos-brooklin-zona-sul-sao-paulo-46m2-aluguel-RS2497-id-2839138074/?source=ranking%2Crp


Faça funcões bem descritas e reutilizaveis;
Escreva o readme e toda documentação necessária;
Utilize metodologia limpa, clean code;
Caso precise de informações adicionais, pergunte até que tenha tudo para produzir o app.
Eu quero que seja possivel ver os pontos dos locais no mapa com traços mostrando a distancia até o local desejado, facilitando a comparação.
Adicione um filtro para poder selecionar entre aqueles que eu quiser.
Pense e implemente quais ferramentas seriam interessantes e importantes para uma melhor experiencia do usuario.
Use formas de UX/UI que deixe o usuario confortavel e impactado visualmente. 
"""