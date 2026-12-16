# Páginas da dona (Aguiiar Lar)

## Páginas da fábrica (fixe no celular)
- Jogo da fábrica, "Reino Encantado das Divas" (desde 25/10): https://claude.ai/artifact/XZAgnZ6G94M1vYAqo8hFAd  (fonte paginas/reino/, leia paginas/reino/LEIA.md; banco: reino/estado, metas, mural, gastos, postagens_resumo)
- Tinder Shopee: https://claude.ai/artifact/U1eK13L3ufz213GvJcXkni  (banco: candidatos, config/geral lote_min 15, central/painel). Aba "📊 Central" no topo (15/11): painel da fábrica. Atualizar: baixar posts da Postagens (ArtifactData list out_dir) → python3 -I paginas/central/montar.py <pasta> > central.json → ArtifactData set central/painel.
- Conferência (triagem): https://claude.ai/artifact/6An95qPxcauMJb3p1umWXk  (banco: conferir)
- Postagens: https://claude.ai/artifact/7HYeGG32XBtjXTcMMoffJt  (banco: posts, esgotados)
- Mural: cada correção nova vira um doc em `mural` no Olimpo {data, tipo: pedido|prompt|geracao|layout|regra|sistema, titulo, citacao, texto, status: feito|a_fazer}.

## Páginas públicas do app (Google Cloud e Meta) — precisam estar como "Qualquer pessoa com o link"
- Página inicial: https://claude.ai/artifact/NFeJrthuivkUBYncT84reg
- Política de Privacidade: https://claude.ai/artifact/UQYvV3fQcDFJY6JUwMAHuS
- Termos de Serviço: https://claude.ai/artifact/6jAFtnW4Q9FKfeSZxX9QyS
- Fontes: paginas/publicas/ (privacidade.html, termos.html, inicio.html)

## Entregas de vídeos (lotes)
- Lote 1: https://claude.ai/artifact/DMQtyDzjzy8wB1eJSUo7N3
- Lote 2: https://claude.ai/artifact/DP19gHaccjC9wpJPZSqDgG
- Lote 3: https://claude.ai/artifact/PkeYXHCqGNgn2SQzEn5QcZ
- Lote 4: https://claude.ai/artifact/HNVx8yXtR7JU8iHzo4a7Pp
- Lote 5: https://claude.ai/artifact/EzPXBc2nyvwsZZ23vxq54P
- Lote 6: https://claude.ai/artifact/L3YyjhZPYWwmTtJiksbch6
- Lote 7: https://claude.ai/artifact/9wkojoYyHxtcXzB2X5ETpW
- Lote 8: https://claude.ai/artifact/CyXSCLFUqs3vHpKq3FDcjd
- Lote 9: https://claude.ai/artifact/6MxPB7wDjj1YzUbiE1LcTr
- Lote 10: https://claude.ai/artifact/HFf5E1nvbF8cPo5Z1rrdpq
- Lote 11: https://claude.ai/artifact/BZV6R6bJVRuncJvHLYp7pi
- Lote 12: https://claude.ai/artifact/2iNpakQfG6L5naxkTiZ6wL
- Teste criado do zero (24/10, banquetas e bicicleta): https://claude.ai/artifact/HEGk1fDqtGvBEuGGHCsZzt

- 27/10: a conferência dos vídeos agora é a aba "Conferir" da Postagens (https://claude.ai/artifact/7HYeGG32XBtjXTcMMoffJt). A Conferência antiga fica só como histórico.
- 27/10 (2): Conferência e Postagens moram no MESMO endereço https://claude.ai/artifact/7HYeGG32XBtjXTcMMoffJt (mesmo banco): página Postagens (index) e página conferencia.html (botão "Conferência →" no topo). Publicar sempre os dois: file_path paginas/postagens.html + files {conferencia.html: paginas/conferencia_pag.html} (gerado de postagens.html com o esqueleto). A Conferência antiga (6An95...) só tem o aviso de mudança.
- 28/10: a Conferência fixada (6An95...) virou um atalho com botão para a Conferência certa dentro da Postagens (fonte paginas/conferencia_atalho.html). Nunca gravar vídeos no banco dela.
- 02/11: Postagens: o que entra por último em "Para postar" vai para o FIM (campo liberado_em gravado no Ok; sem ele, a data do lote) + lupa "Procurar produto" (Para postar, Reels, Postados, Esgotados). Quem gravar posts direto no banco deve pôr liberado_em = agora.
- Pasta de troca com o Kevin (Horst Ads Excluídos): https://drive.google.com/drive/folders/1cYV-TSkE_cFpWPrItY5L65JD5s5rcDi6  (ver produto-campeao/afiliados/TROCA_EXCLUIDOS.md)
- 15/11: Postagens: rodízio de modelo (a dona: "se tomar punição posso tomar 3 ao mesmo tempo"). "Para postar" mostra só UM modelo por vez, 2 dias cada: A em 15-16/11, B 17-18, C 19-20, A de novo... (função rodizio() em paginas/postagens.html). Os outros ficam guardados e aparecem na vez deles. A página publicada tinha a aba TikTok Shop que faltava no repositório: agora está no repositório também.
- 27/11: Postagens: rodízio de modelo REMOVIDO (a dona testou e não mudou nada). "Para postar" volta a mostrar A, B e C juntos, produtos mais antigos primeiro (ordem do lote, depois a hora do Ok). Versão publicada partiu da que estava no ar (aba TikTok Shop de 25/11 incluída).
- 02/12: limpeza do armazenamento da Postagens: apagados 13 vídeos soltos (nenhum pedido da aba TikTok Shop usava), ~111 MB. Nada usado foi apagado.
- 02/12 (2): Postagens "desorganizada": em "Para postar" o mesmo produto aparecia picado (A, outro produto, B...) porque a ordem usava a hora do Ok antes da ordem do lote. Agora cada produto fica inteiro (A, B, C juntos), na ordem do lote. A versão publicada partiu da que estava no ar (botão 🧹 Liberar espaço de 01/12 incluído).
- 16/12: Postagens, aba Esgotados: o último clicado (Esgotado ou "Ainda esgotado") fica em primeiro (campo clicado_em; sem ele, marcado_em).
