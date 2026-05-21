# Azcárate — gráficos interativos

Mini-site estático para compartilhar com alunos os gráficos interativos do material de Azcárate et al. sobre monitoramento de carga.

## Arquivos

- `index.html`: página de entrada para os alunos.
- `heatmap_zscore.html`: heatmap interativo de z-score intra-jogador.
- `scatter_media_cv.html`: scatter interativo de média semanal x CV.
- `hotmart_heatmap.html`: versão otimizada para iframe da Hotmart.
- `hotmart_scatter.html`: versão otimizada para iframe da Hotmart.
- `fallback/`: versões PNG caso o navegador do aluno não carregue o gráfico interativo.

## Como publicar

Opção recomendada: Cloudflare Pages.

1. Acesse Cloudflare Pages.
2. Escolha a opção de upload direto ou drag and drop.
3. Envie a pasta `azcarate-graficos-interativos` ou o arquivo `azcarate-graficos-interativos.zip`.
4. Use o link gerado como material complementar na Hotmart.

Alternativas: Netlify Drop ou GitHub Pages.
