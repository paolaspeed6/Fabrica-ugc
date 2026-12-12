# Lições (mais novas em cima)

- 2026-10-18 · Coleção Luxo aprovada (memoria/colecao-luxo.md). auditar_video.py dava falso alarme com câmera em movimento real (gancho) e com mergulho ao preto (fusão) → gancho agora mede bordas de letras (1º quadro / 1,2 s ≥ 0,7) e corte que passa pelo preto (brilho < 35) não conta como dupla exposição.
- 2026-10-18 · Poltrona (sessão de edição): edição sem a fábrica carregada (stickers, emoji) e recolor por máscara HSV (pixels bugados) reprovados → regras 9 e 10. Vídeos Veo com mão inventada: Camera_filming_green_lounge_chair ~0,75-5,75 s; Camera_filming_green_suede_chair ~0,75-3,5 s (limpo 3,75-6 s).
- 2026-10-18 · API Gemini grátis: imagem e Veo com cota 0; texto, visão e voz grátis (agentes/prompts_da_dona.md). Whisper não baixa modelo sem `*.hf.co` na rede (us.aws.cdn.hf.co, cas-server.xethub.hf.co).
- 2026-10-18 · Referências q09-q16: as cenas eram foto do anúncio com movimento por código (mover_foto.py), por isso quase paradas (movimento 0,5-1,6) e a capa sem gancho → criado `video-teste/auditar_video.py` (movimento por cena, gancho no 1º quadro, fusão fantasma, áudio, duração), ligado ao `fazer_lista.py`.
- 2026-10-16 · Lista1015 (revisão da dona): cenas de IA pagas trocadas por foto real em 15 produtos (desmonte de prateleira, planta andando, celular, parafusos inventados, letras tortas, pegador do lado errado) → o roteiro decide CÓDIGO ou IA por cena antes de gastar (regras_de_erros.md, seção 0).
- 2026-10-16 · Escrivaninha: close da "sapata niveladora" por IA inventou parafuso → close de mecanismo só com foto real.
- 2026-10-16 · 3 edições Shopee no mesmo layout → a dona quer 3 layouts diferentes (faixas, letras no topo, cartão com selo) para testar conversão.
- 2026-10-16 · Layout com título no topo: letra branca sumia em fundo claro → degradê do topo reforçado.
- 2026-10-16 · #achadinhosshopee genérica e saturada → 4 hashtags de nicho.
- 2026-10-16 · Botão de baixar gerava nome sem extensão para vídeos guardados como asset → nome = id + ".mp4".

- 2026-10-15 · Tapete v2: mudar o "nome" de um pNN.json sem apontar "clipe" para as cenas existentes faria o produzir.py gerar tudo de novo (pago) → sempre fixar "clipe" ao reaproveitar e rodar com TETO_LOTE_USD=0 quando o trabalho deve ser grátis.
- 2026-10-15 · Tapete v2 (QC): texto pequeno do Reels sem quebra de linha passava da borda de 1080 px; fichas da Shopee passavam do cartão com título de 2 linhas → medir textos antes de renderizar.

- 2026-10-15 · Poltrona: cena 3 veio com faixas brancas em cima e embaixo → corrigido cortando de graça; o portão A agora reprova faixas/bordas.
- 2026-10-15 · Poltrona: garrafas de vinho apareceram porque o prompt dizia "no bottles" → descrever só o que existe; produzir.py usa PROIBIDO positivo.
- 2026-10-15 · Poltrona: cor bege em vez do azul da foto 01 → a foto 01 é sempre a referência; checagem exige fotos[0] = 01.jpg.
- 2026-10-15 · Tapete: letras da embalagem tortas → embalagem real composta por código (compor_embalagem.py) com rastreio de câmera.
- 2026-10-15 · Capacete: giro inventou a frente → TRAVA_ANGULO; giro grande só com angulos_reais.
- 2026-10-15 · Vários: texto cobrindo o produto → conferir o último quadro; subir/escala por versão.
- 2026-10-21: motosserra p24 saiu com logo "TOYIAMA" (close de IA) e título encostando na borda; refeita. Ver regra 14.

- 2026-10-24: o teste do zero foi entregue só na página de baixar e esqueci Drive + Conferência. Agora há `conferencia.py` e `CHECKLIST.md` no modelo, e a regra 16.

- 2026-10-26: Lista 25/10 A, Fiscal de imagem reprovou muito por borda, costas, escala, fundo com objetos e letra inventada. Viraram frases fixas no FIM do gerar.py (regra 17).
- 2026-10-28: Lista 27/10 D, nos resgates o clipe de câmera fixa da IA pôs cachorro, vapor e marca d'água, e o Gemini deixou passar a marca d'água. Resgate passou a usar câmera por código sobre a imagem aceita (regra K19).
- 2026-10-29: Lista 29/10 A, fase2 gerou clipes e parou na edição sem textos.json (textos.py esquecido). O produzir.sh passou a checar antes de gastar (regra K20).
- 2026-11-02: Lista 02/11 A, emoji no gancho virou quadradinho em 5 vídeos A (o layout não desenha emoji). textos.py tira emoji sozinho; ganchos.md sem emoji (K25).
- 02/11 (Lista 02/11 C): emoji no gancho vira ☒ no vídeo (fonte sem emoji). Regra K26; textos.py limpa sozinho.
- 11/11 (Lista 11/11 B): texto vazio (null) na 2ª linha grande de uma faixa do layout B (`b.cenas[i][1]`) quebrou a edição de p02 e p05
  (refeita grátis). Só a 3ª linha pode ser null; o `textos.py` agora trava antes dos clipes.
- 13/11: texto dos layouts A e C cobria lustres e plafons (produto no topo). Regra K28; o editor mede e desce o texto sozinho.
- 13/11: a dona quer legenda da Shopee só com palavras-chave de busca e hashtags do produto. Regra K29.
- 25/11: a troca com o Kevin ficou 15 dias cega (token sem acesso aos arquivos dele) e eu reportava "nada novo". Agora há trava em código (trava_kevin.py) que impede semear e gerar sem a checagem pelo conector.
- 25/11: integração de mão única (Drive→PC) deixa o Tinder desatualizado; todo robô que decide produto devolve o resultado ao Tinder.
- 09/12: contar vídeos com um detector só (cor do botão) deixou passar produto com 20 vídeos. Erro de leitura tem que pender para DESCARTAR, nunca para aprovar.
- 10/12: corrigir só o robô não basta: as decisões antigas gravadas com a regra errada continuavam valendo na Produção e no Tinder. Ao mudar uma régua, invalidar as aprovações velhas em todo lugar que as lê.

- 12/12: aba Conferir da Postagens ficou vazia (coleção conferir grande demais para ouvir inteira, erro silencioso). Corrigido: ouve só status pendente/editar/editando/resgatar. Coleção grande = ouvir com filtro.
- 12/12: borda era 53% das reprovações (rembg mede vizinhos). Gemini confirma antes de reprovar; refação por borda usa a guia (K37).
- 12/12: pedido 20261208-130309 produzido 2x (Lista 11/12 A e Lista 08/12 A). Antes do 1º gasto, olhar producao_status do pedido (K38).
- 12/12: lote duplicado (0812A = 1112A, US$ 3,27 a mais). Causa: a conversa principal abriu um lote novo para o mesmo pedido e deixou a conversa antiga esperando o OK; a dona deu OK lá. Regra: ao abrir conversa substituta, avisar a antiga e pedir para a dona arquivar.
