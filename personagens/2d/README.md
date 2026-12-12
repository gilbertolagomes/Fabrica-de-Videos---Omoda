# Elenco 2D — vídeos educativos OMODA & JAECOO

![Folha do elenco](folha-do-elenco.png)

## Arquivos
| Personagem | Vetor (editável) | PNG transparente (800×1920) |
|---|---|---|
| Gilberto — apresentador | [01-gilberto.svg](01-gilberto.svg) | [png/01-gilberto.png](png/01-gilberto.png) |
| Pedro — mecânico | [02-pedro.svg](02-pedro.svg) | [png/02-pedro.png](png/02-pedro.png) |
| Vinicius — vendedor | [03-vinicius.svg](03-vinicius.svg) | [png/03-vinicius.png](png/03-vinicius.png) |
| Ricardo — cliente cético | [04-ricardo.svg](04-ricardo.svg) | [png/04-ricardo.png](png/04-ricardo.png) |
| Lucas — cliente jovem | [05-lucas.svg](05-lucas.svg) | [png/05-lucas.png](png/05-lucas.png) |
| Fernanda — cliente mãe | [06-fernanda.svg](06-fernanda.svg) | [png/06-fernanda.png](png/06-fernanda.png) |
| Juliana — cliente arquiteta | [07-juliana.svg](07-juliana.svg) | [png/07-juliana.png](png/07-juliana.png) |

- **PNG**: pronto para arrastar no CapCut, Canva, Premiere, After Effects etc.
- **SVG**: vetor, não perde qualidade em nenhum tamanho e abre no Illustrator, Figma, Canva e After Effects para animar (cada parte do corpo é um elemento separado).

## Estilo visual (regras para manter o elenco consistente)
- **Flat 2D com contorno** escuro `#26262B`, espessura uniforme, cantos arredondados.
- **Proporção**: cabeça grande (~1/4,5 da altura), corpo simples, pose de frente. Ideal para vídeos explicativos.
- **Cores chapadas**, no máximo uma sombra suave (barba, pescoço). Sem degradê, sem textura.
- **Olhos** brancos com íris colorida e brilho; bochechas rosadas leves.
- **Fundo transparente**: o cenário (showroom, oficina, test drive) entra por trás na edição.

## Logo da marca
O selo no peito do Gilberto é um **marcador genérico**. Na edição, coloque por cima o **logo oficial OMODA & JAECOO** fornecido pela marca/concessionária. Não redesenhe o logo.

## Gerar cenas novas com IA no mesmo estilo
Anexe o PNG do personagem como referência e comece o prompt com este estilo:
```
Flat 2D vector cartoon illustration, explainer video style, uniform dark outlines, solid flat colors, no gradients, big head simple body proportions, friendly expression, clean background.
```
Depois, descreva a cena (ex.: *"the same character pointing at the touchscreen of a modern SUV dashboard"*). A descrição física de cada personagem está nas fichas em `../`.

## Editar / criar variações
Os personagens são gerados por código em [gerar_personagens.py](gerar_personagens.py): cores, roupas, cabelo e poses ficam em uma função por personagem. Depois de editar:
```bash
python3 gerar_personagens.py
```
