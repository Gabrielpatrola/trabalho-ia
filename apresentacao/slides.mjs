// A apresentação deriva da cópia íntegra do modelo PPGCOMP e dos resultados locais.
import fs from 'node:fs/promises';
import path from 'node:path';
import {createHash} from 'node:crypto';
import {execFileSync} from 'node:child_process';
import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';
import {FileBlob, PresentationFile, Presentation} from '@oai/artifact-tool';
import sharp from 'sharp';

const {RUNTIME_PYTHON, SKILL_DIR, BUILD_DIR} = process.env;
const plan = path.join(BUILD_DIR, 'final');
const helpers = path.join(SKILL_DIR, 'container_tools');
const {applyPresentationChartFont, finalizePresentation, makeSpeakerNotesParagraphs, makeNativeBulletParagraphs} =
  await import(pathToFileURL(path.join(helpers, 'artifact_tool_utils.mjs')));
const src = path.resolve('modelo.pptx');
const sha = createHash('sha256').update(await fs.readFile(src)).digest('hex');
assert.equal(sha, '73329752bf5063b98a84bfcf4d3b0b998b8e778386604c78fd883ec3566a014d');
const font='Times New Roman', azul='#234DD4', preto='#000000', branco='#FFFFFF';
const fontPolicy={basis:'reference', families:[font], referencePath:src, referenceSha256:sha};
const deck=await PresentationFile.importPptx(await FileBlob.load(src));
const initial=(await deck.inspect({select:'$.slides[*]',include:['id','layout','elements.id','elements.name']})).records;
assert.equal(initial.length,8);
// O arquivo usa caixas de texto comuns. Não há placeholder de título na capa.
// Mantenha a identidade institucional e substitua apenas os campos da apresentação.
// O modelo 1 traz uma faixa lateral. O 2 dá largura a gráficos e à captura.
for(const i of [7,4,3,2]) deck.delete(initial[i].id);
const [,base,wide]=deck.slides.items;
for(let i=0; i<3; ++i) {base.duplicate(); wide.duplicate();}
const S=[null,...deck.slides.items];
assert.equal(S.length,11);
const nota=[], titulos=[];
const dicas=[null,
  'Apresente o produto e a pergunta que orientou a comparação.',
  'Aponte para as duas imagens. A ideia de embaralhar os pixels serve só para explicar a diferença entre os modelos.',
  'Mostre 26 de julho e 4 de setembro no ponto 14. A classe do ponto resume o começo e o fim da série.',
  'Use a tabela para explicar as três etapas. O agrupamento mantém os vizinhos juntos.',
  'Compare B com C para a taxa de aprendizado e B com D para o bloco extra.',
  'Siga a curva azul até a penúltima época. Treinar muda os pesos. Validar ajuda a escolher quais guardar.',
  'Leia os acertos da esquerda para a direita. Para explicar precisão e recall, mantenha os 105 acertos e troque o total.',
  'Leia a matriz por linha. A linha mostra a referência e a coluna indica a previsão.',
  'Abra antes o Caso 01 com a referência oculta. Revele a classe, passe ao Caso 03 e volte aos slides. Se faltar tempo, use a captura.',
  'Mostre os dois pontos. Uma cena é a imagem maior da qual saíram os recortes. A mesma cena pode conter locais distantes.'
];
const sec = [0,30,60,90,75,105,120,90,90,75,75];
const tempo = n => Math.floor(n/60)+':'+String(n%60).padStart(2,'0');
const semLinha={style:'solid',fill:'none',width:0};
const porId = (k,id) => {
  const obj=S[k].shapes.items.find(q=>q.name.startsWith('Google Shape;'+id+';'));
  assert(obj,'O modelo mudou. Confira a forma '+id+' no slide '+k);
  return obj;
};
const ret = (left,top,width,height)=>({left,top,width,height});
function escrever(k,txt,box,pt,op={}) {
  const {nome='Texto',cor=preto,negrito=false,alinhamento='left',espaco=1,alvo,vertical='middle'}=op;
  if(['Title','Subtitle','Panel heading'].includes(nome)) assert(!txt.trim().endsWith('.'));
  const elemento=alvo??S[k].shapes.add({name:nome,geometry:'textbox',position:box,fill:'none',line:semLinha});
  if(alvo) {alvo.name=nome; alvo.position=box;}
  elemento.text=txt;
  elemento.text.style={typeface:font,fontSize:pt+'pt',bold:negrito,italic:false,color:cor,
    alignment:alinhamento,verticalAlignment:vertical,autoFit:'none',wrap:'square',
    insets:0,lineSpacing:espaco};
  return elemento;
}
function bloco(k,tema,titulo,frase,y,altura,pt=20) {
  titulos[k]=titulo;
  // A faixa e o rótulo branco sobreposto pertencem ao modelo, como os logotipos da capa e do fecho.
  escrever(k,tema,ret(9,263,364,194),28,{nome:'Tema',cor:branco,negrito:true,alinhamento:'center',alvo:porId(k,151)});
  escrever(k,titulo,ret(448,80,795,74),32,{nome:'Title',cor:azul,negrito:true,alvo:porId(k,153)});
  escrever(k,frase,ret(448,y,752,altura),pt,{alvo:porId(k,152),espaco:1.5,alinhamento:'justify'});
}
function faixa(k,titulo,frase,box,pt=19) {
  titulos[k]=titulo;
  escrever(k,titulo,ret(46,67,665,70),28,{nome:'Title',cor:branco,alvo:porId(k,183)});
  escrever(k,frase,box,pt,{alvo:porId(k,184),espaco:1.5,alinhamento:k===9||k===6?'left':'justify'});
}
function tabela(k,values,x,y,widths,h,pt=18,op={}) {
  const rows=values.length, columns=widths.length;
  const tab=S[k].tables.add({rows,columns,left:x,top:y,width:widths.reduce((t,v)=>t+v,0),
    height:rows*h,columnWidths:widths,values});
  tab.styleOptions={headerRow:false,firstColumn:false,bandedRows:false,bandedColumns:false};
  for(let r=0;r<rows;r++) {
    tab.rows[r].height=h;
    for(let c=0;c<columns;c++) {
      const cel=tab.getCell(r,c), ehDestaque=r===op.destaque;
      cel.fill=r===0?azul:ehDestaque?'#E5ECFF':r%2?branco:'#F4F6FC';
      cel.margins={left:12,right:12,top:3,bottom:3};
      cel.anchor='center';
      cel.text.style={typeface:font,fontSize:pt+'pt',bold:r===0||ehDestaque,color:r===0?branco:preto,
        alignment:c===0||op.esquerda?.includes(c)?'left':'right',verticalAlignment:'middle'};
    }
  }
  tab.borders.assign({style:'solid',fill:'#C9D4ED',width:1});
  return tab;
}
async function figura(k,file,alt,box,pixel=false) {
  const blob=pixel
    ?await sharp(file).resize(600,600,{kernel:'nearest'}).png().toBuffer()
    :await fs.readFile(file);
  S[k].images.add({blob,contentType:'image/png',alt,fit:'contain',position:box});
}
function anotar(k,cues,sources) {
  const inicio=sec.slice(0,k).reduce((s,n)=>s+n,0);
  const duracao=tempo(inicio)+' a '+tempo(inicio+sec[k])+' ('+tempo(sec[k])+')';
  const par=makeSpeakerNotesParagraphs({cues:[duracao,...cues],sources});
  for (const p of par) {
    const t=p.runs[0];
    if(t?.run==='Notes') t.run='Fala';
    if(t?.run==='Sources') t.run='Fontes';
  }
  S[k].speakerNotes.text=par;
  nota.push({k,titulo:titulos[k],duracao,dica:dicas[k],cues,sources});
}
const csv=rel=>JSON.parse(execFileSync(RUNTIME_PYTHON,['-c',
  'import csv,json,sys; print(json.dumps(list(csv.DictReader(open(sys.argv[1],encoding="utf-8-sig")))))','../'+rel],
  {encoding:'utf8',maxBuffer:10000000}));
const json=async rel=>JSON.parse(await fs.readFile('../'+rel,'utf8'));
const inteiro=n=>Number(n).toLocaleString('pt-BR');
const decimal=(n,d=4)=>Number(n).toFixed(d).replace('.',',');
const pct=(n,d=1)=>decimal(n*100,d)+'%';
const dataBR=d=>d.split('-').reverse().join('/');
const caminho=p=>'../'+p.image_path;
const RSDD='R. M. G. Ventura, C. R. de Musis, T. M. Ventura e A. M. V. Corbelino II (2023). RSDD: um Conjunto de Dados para Modelagem de Desmatamentos. XIV WCAMA, p. 159–162. https://doi.org/10.5753/wcama.2023.230675';
const release='RSDD, versão 1.0, rsdd20210130_dataset.zip. https://github.com/demusis/srdesmatamentos/releases/tag/1.0';
const rotulos='Código dos autores do RSDD, função updatePointImgClass. https://github.com/demusis/srdesmatamentos/blob/1.0/filters.py#L596-L683';
const WVC='B. Panacho Ferreira, P. H. Campos Moreira, L. H. F. P. Silva e J. F. Mari (2025). Evaluating Deep Learning Models for Effective Weed Classification in Agricultural Images. RITA, 32(1), p. 265–272. https://doi.org/10.22456/2175-2745.143490';
const manifesto='dados/manifesto.csv e resultados/auditoria.json.';
const auditoria='docs/auditoria_revisao.json e imgs.csv. O vínculo com cada cena usa o identificador do ponto e a data final.';
const resumo='resultados/metricas.csv e resultados/selecao.json.';
const previsoes='resultados/teste.csv, previsões individuais após a seleção pela validação.';

titulos[1]='CNNs e Random Forest na classificação de áreas desmatadas e conservadas em recortes Sentinel-2';
escrever(1,titulos[1],ret(498,399,733,110),23,{nome:'Title',alvo:porId(1,142),negrito:true});
escrever(1,'Gabriel Almeida',ret(498,518,710,40),20,{nome:'Aluno'});
escrever(1,'Tópicos Avançados em Inteligência Artificial',ret(498,561,710,38),17,{nome:'Disciplina'});
anotar(1,[
  'Olá, sou Gabriel Almeida. Meu projeto usa imagens de satélite de Mato Grosso para classificar uma área como conservada ou desmatada. A pergunta foi se uma rede neural pequena conseguiria acertar mais do que um modelo que usa só a distribuição das cores.'
],[RSDD,release]);

const audit=await json('resultados/auditoria.json');
const revisao=await json('docs/auditoria_revisao.json');
assert.equal(revisao.sha256_manifesto, audit.sha256_manifesto);
const amostras=csv('dados/manifesto.csv');
assert.equal(audit.sha256_manifesto,createHash('sha256').update(await fs.readFile('../dados/manifesto.csv')).digest('hex'));
const treino=amostras.filter(p=>p.split==='treino');
const imagens=csv('dados/brutos/imgs.csv');
const dataISO=p=>[p.Year,p.Month.padStart(2,'0'),p.Day.padStart(2,'0')].join('-');
const serie=treino.find(p=>p.point_id==='14');
const dupla=['0','1'].map(c=>treino.find(p=>p.label===c && p!==serie));
const classes=['Conservada','Desmatada'];
assert(serie.label==='1' && dupla[0].date===dupla[1].date);
bloco(2,'PROBLEMA','Área conservada ou desmatada?',
  'Em recortes de 20 × 20 pixels, a CNN acerta mais que o Random Forest baseado em cores?',508,123,21);
for (let i=0;i<2;i++) {
  const x=493+i*376;
  await figura(2,caminho(dupla[i]),classes[i]+', ponto '+dupla[i].point_id,ret(x,172,264,264),true);
  escrever(2,classes[i],ret(x,444,264,46),20,{alinhamento:'center',nome:'Legenda'});
}
escrever(2,'Rótulos de referência de dois recortes de treino de Mato Grosso em '+dataBR(dupla[0].date)+'.',
  ret(448,630,780,47),14.5,{nome:'Fonte'});
anotar(2,[
  'Estas imagens são do mesmo dia. Segundo o RSDD, a área da esquerda está conservada e a da direita está desmatada. Cada recorte tem só quatrocentos pixels.',
  'Imagine que eu embaralhe os pixels. A quantidade de verde continua igual, mas uma faixa de vegetação pode desaparecer. O Random Forest que eu usei recebe um resumo das cores. Para ele, esse resumo continuaria igual. Já uma rede convolucional, ou CNN, consegue observar que cores aparecem lado a lado.',
  'Para comparar os dois métodos, primeiro precisei definir qual imagem usar de cada lugar.'
],[release,manifesto,'Primeiro ponto de treino de cada classe por ordem de identificador, exceto o exemplo temporal do slide seguinte. Amostras '+dupla.map(p=>p.sample_id).join(' e ')+'.']);

const datas=imagens.filter(p=>p.PointId===serie.point_id).map(dataISO).sort();
assert.equal(datas.at(-1),serie.date);
bloco(3,'DADOS','A última imagem de cada ponto',
  'O RSDD reúne '+inteiro(audit.imagens)+' imagens de 2017. Usei a última das quatro datas de cada ponto, totalizando '+inteiro(audit.selecionadas)+' recortes.',151,104,19);
for(const [i,d] of datas.entries()) {
  const x=448+i*194;
  const arq=serie.point_id.padStart(5,'0')+'-'+dataBR(d).replaceAll('/','-')+'.png';
  await figura(3,'../dados/brutos/Snaps/'+arq,'Ponto '+serie.point_id+' em '+dataBR(d),ret(x,282,168,168),true);
  escrever(3,dataBR(d),ret(x,458,168,40),17,{alinhamento:'center',nome:'Data',negrito:i===3,cor:i===3?azul:preto});
}
escrever(3,'No ponto '+serie.point_id+', a ordem alfabética indicaria 26/07. A data final é 04/09.',ret(448,506,770,60),18);
escrever(3,'Os '+audit.classes_originais['0']+' pontos de classe 0 começam e terminam conservados.\nOs '+audit.classes_originais['2']+' de classe 2 começam conservados e terminam desmatados.',ret(448,569,775,95),17,{espaco:1.25});
anotar(3,[
  'O RSDD foi apresentado por Ventura e colaboradores. Ele reúne '+inteiro(audit.imagens)+' imagens do Sentinel-2, com quatro datas para cada um dos '+inteiro(audit.pontos)+' pontos de Mato Grosso.',
  'A primeira dificuldade foi entender o rótulo. O código zero indica que a área começou e terminou conservada. O código dois indica que ela começou conservada e terminou desmatada. Se eu repetisse a resposta final nas quatro datas, ensinaria à rede que a primeira imagem já mostrava desmate.',
  'Por isso, usei só a última imagem. Olhem o ponto '+serie.point_id+'. Como o dia vem antes do mês no nome, o arquivo de 26 de julho aparece depois do de 4 de setembro. Para evitar essa troca, o programa compara ano, mês e dia. Ficaram '+audit.classes_originais['0']+' imagens conservadas e '+audit.classes_originais['2']+' desmatadas.'
],[RSDD,rotulos,release,manifesto,'docs/auditoria_revisao.json, comparação com a ordenação alfabética dos nomes dos PNGs.','Série de treino do ponto '+serie.point_id+' em imgs.csv e Snaps. A classe do ponto resume os extremos da série.']);

const partes=audit.particoes;
const dmin=Math.min(...Object.values(audit.minimos_km));
bloco(4,'DIVISÃO\nESPACIAL','Vizinhos ficam no mesmo grupo',
  'O DBSCAN reuniu pontos a até 1 km de distância. Cada grupo ficou inteiro no treino, na validação ou no teste.',155,119,18.5);
const nomes={treino:'Treino',validacao:'Validação',teste:'Teste'};
tabela(4,[['Partição','Grupos','Conservada','Desmatada','Total'],
  ...Object.entries(partes).map(([k,v])=>[nomes[k],...[v.grupos,v.conservada,v.desmatada,v.total].map(inteiro)])],
  448,298,[146,116,184,188,118],57,17);
escrever(4,'Nenhum dos '+inteiro(audit.grupos)+' grupos aparece em duas partições. A menor distância entre partições foi de '+inteiro(Math.round(dmin*1000))+' metros.',
  ret(448,540,752,135),18,{espaco:1.5,alinhamento:'justify'});
anotar(4,[
  'Outra dificuldade foi separar os dados. Dois pontos vizinhos podem mostrar trechos quase iguais da mesma paisagem. Se um entra no treino e o outro no teste, a avaliação pode ficar fácil demais.',
  'Usei um algoritmo chamado DBSCAN para manter juntos os pontos a até um quilômetro, inclusive quando um vizinho liga outros dois.',
  'Os modelos aprenderam com '+inteiro(partes.treino.total)+' imagens. Com outras '+partes.validacao.total+', comparei as versões das redes e escolhi os pesos. As '+partes.teste.total+' restantes serviram para medir o resultado final. No fim da apresentação, vou mostrar um limite dessa separação.'
],[manifesto,auditoria,'preparacao.py, funções separar e conferir. Distância mínima entre pontos de partições diferentes, arredondada para o metro mais próximo.']);

const cfg=await json('config.json'), exp=cfg.experimentos, cnn=cfg.cnn;
const ids=Object.keys(exp), redes=ids.filter(id=>id!=='A');
assert.deepEqual(ids,['A','B','C','D']);
const taxa=id=>String(exp[id].lr).replace('.',',');
const atributos=3*(exp.A.bins+2);
bloco(5,'MODELOS','Random Forest e três CNNs',
  'O Random Forest recebe '+atributos+' medidas de cor por imagem. As CNNs recebem os pixels e aprendem a combinar regiões vizinhas.',156,112,18.5);
tabela(5,[['Classificador','Configuração','Taxa de aprendizado'],
  ['A. Random Forest',exp.A.arvores+' árvores','Não se aplica'],
  ...redes.map(id=>[id+'. CNN de '+exp[id].canais.length+' blocos',exp[id].canais.join(', ')+' canais',taxa(id)])],
  448,290,[239,233,280],48,17,{esquerda:[1]});
escrever(5,'Cada bloco aplica convolução '+cnn.kernel+' × '+cnn.kernel+', ReLU e max pooling. As redes partiram de pesos aleatórios, sem aumento de dados.',
  ret(448,544,752,125),18,{espaco:1.5,alinhamento:'justify'});
anotar(5,[
  'Na primeira linha, o modelo A é o Random Forest. Para cada canal, vermelho, verde e azul, contei a frequência de '+exp.A.bins+' faixas de intensidade e calculei a média e o desvio padrão. Isso dá '+atributos+' valores por imagem. Com esses dados e os rótulos, o modelo ajustou '+exp.A.arvores+' árvores de decisão e combinou as respostas delas.',
  'Nas CNNs, dividi os valores dos pixels por '+cfg.preprocessamento.escala+' para que ficassem entre zero e um. Cada bloco examina regiões de três por três pixels. A ReLU zera os valores negativos e o max pooling guarda o maior valor de cada janela de dois por dois.',
  'B e C têm dois blocos. Mudei a taxa de aprendizado, que controla o tamanho dos ajustes. Em D, mantive a taxa de B e acrescentei um bloco. Isso também aumentou o número de parâmetros.'
],['config.json, redes.py e treino.py. As quatro configurações usam os mesmos recortes.', 'L. Breiman (2001). Random Forests. Machine Learning, 45, p. 5–32. https://doi.org/10.1023/A:1010933404324','PyTorch. https://docs.pytorch.org/docs/stable/nn.html','scikit-learn. https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestClassifier.html']);

const sel=await json('resultados/selecao.json');
const valid=await json('resultados/metricas_validacao.json');
const val=Object.fromEntries(valid.map(v=>[v.modelo,v]));
const main=sel.principal;
const hist=Object.fromEntries(redes.map(id=>[id,csv('resultados/historico_'+id+'.csv')]));
// A leitura oral interpreta os resultados concretos. Uma execução diferente exige revisá-la.
assert(sel.dois_blocos==='B'&&main==='D'&&redes.every(id=>hist[id].length===cnn.epocas),
  'A seleção ou o orçamento mudou. Revise a interpretação no roteiro.');
assert.equal(revisao.sha256_previsoes_teste,createHash('sha256').update(await fs.readFile('../resultados/teste.csv')).digest('hex'));
assert.equal(revisao.sha256_selecao,createHash('sha256').update(await fs.readFile('../resultados/selecao.json')).digest('hex'));
const fonteGrafico='resultados/historico_B.csv, historico_C.csv e historico_D.csv. F1 macro de validação por época, nas mesmas '+partes.validacao.total+' imagens.';
faixa(6,'Treinamento e validação',
  'Treinei as redes por '+cnn.epocas+' épocas no PyTorch, com '+cnn.otimizador+', entropia cruzada e lotes de até '+cnn.lote+' imagens.\nA CNN D atingiu '+decimal(val.D.f1_macro)+' na época '+val.D.melhor_epoca+' e caiu para '+decimal(hist.D.at(-1).f1_macro)+' na época '+cnn.epocas+'. O aplicativo usa os pesos da época '+val.D.melhor_epoca+'.',ret(64,540,1165,135),18);
tabela(6,[['Modelo','Época','Acurácia','F1 macro'],...valid.map(v=>[
  v.modelo==='A'?'A. RF':v.modelo+'. CNN',String(v.melhor_epoca??'∗'),pct(v.acuracia,2),decimal(v.f1_macro)
])],65,212,[116,103,134,139],56,16.5,{destaque:4});
escrever(6,'∗ A floresta não treina por épocas.',ret(65,497,482,44),15,{nome:'Observação'});
const estiloGrafico={typeface:font,fontSize:'13pt',fill:preto};
const curva=S[6].charts.add('line',{
  position:ret(578,171,653,369),title:'F1 macro de validação por época',titleTextStyle:{typeface:font,fontSize:'18pt',fill:azul,bold:true},
  categories:hist.B.map(l=>l.epoca),
  series:redes.map((id,i)=>({name:'CNN '+id,values:hist[id].map(r=>Number(r.f1_macro)),valuesFormatCode:'0.0000',
    line:{style:['solid','dashed','solid'][i],fill:['#444E66','#AC481C','#153EB6'][i],width:i===2?3.6:2.5},
    marker:{symbol:'none'},smooth:false})),
  hasLegend:true,legend:{position:'top',overlay:false,textStyle:estiloGrafico},
  lineOptions:{smooth:false},chartLine:semLinha,plotAreaLine:semLinha,
  xAxis:{visible:true,majorGridlines:null,textStyle:{...estiloGrafico,fontSize:'12pt',rotation:-45}},
  yAxis:{visible:true,min:0.7,max:0.915,majorUnit:0.05,numberFormatCode:'0.00',
    textStyle:estiloGrafico,majorGridlines:{style:'solid',fill:'#CFD6E4',width:1}}
});
applyPresentationChartFont(curva,{fontFamily:font});
anotar(6,[
  'Treinei as três redes do zero no PyTorch. No começo, os pesos recebem valores aleatórios. Durante o treino, a rede ajusta esses números para reconhecer padrões nas imagens.',
  'Por exemplo, se a imagem está marcada como desmatada e a rede dá um escore alto para conservada, o erro é grande. A entropia cruzada mede esse erro. O programa calcula como o erro mudaria se cada peso variasse um pouco. Com essa informação, o otimizador Adam ajusta os pesos para tentar reduzir o erro.',
  'Isso acontece em lotes de até '+cnn.lote+' imagens. Quando a rede passa pelas '+inteiro(partes.treino.total)+' imagens de treino, termina uma época. As três redes completaram '+cnn.epocas+' épocas.',
  'Depois de cada época, conferi o desempenho nas '+partes.validacao.total+' imagens de validação, sem alterar os pesos. Para escolher os pesos, usei o F1 macro. Ele combina precisão e recall para cada classe e depois calcula a média entre as duas.',
  'Aqui está uma dificuldade. Olhem o fim da curva azul. O melhor resultado foi '+decimal(val.D.f1_macro)+' na época '+val.D.melhor_epoca+'. Na última, caiu para '+decimal(hist.D.at(-1).f1_macro)+'. Como o programa salvava os pesos sempre que a validação melhorava, consegui usar a versão da época '+val.D.melhor_epoca+' no aplicativo.'
],[resumo,fonteGrafico,'config.json, treino.py e avaliacao.py. O maior F1 macro de validação define os pesos. Dropout de 20% apenas no treino. A parada antecipada tinha paciência de cinco épocas. Em empate, vale a menor perda de validação e depois a primeira época.']);

const resultados=(await json('resultados/avaliacao.json')).resultados;
const teste=Object.fromEntries(resultados.map(v=>[v.modelo,v]));
const {A,B,D}=teste, corretas=v=>v.vn+v.vp, diferenca=corretas(D)-corretas(A);
const nTeste=partes.teste.total;
assert.deepEqual(Object.keys(teste),sel.teste);
assert(D.f1_macro>B.f1_macro&&B.f1_macro>A.f1_macro);
for (const v of [...resultados,...valid]) {
  assert.equal(v.sha256_manifesto,audit.sha256_manifesto);
  assert.equal(v.sha256_checkpoint,sel.checkpoints[v.modelo]);
}
faixa(7,'Resultados nos '+nTeste+' recortes de teste',
  'A CNN D acertou '+corretas(D)+' recortes. Foram '+diferenca+' acertos a mais que o Random Forest e '+(corretas(D)-corretas(B))+' a mais que a CNN B nesta divisão.',ret(70,501,1140,145),21);
const nomesTeste={A:'A. Random Forest',B:'B. CNN de 2 blocos',D:'D. CNN de 3 blocos'};
escrever(7,'Precisão e recall referem-se à classe Desmatada. O teste inclui '+D.suporte_1+' recortes por classe.',
  ret(70,167,1150,65),19);
tabela(7,[['Modelo','Acertos','Acurácia','Precisão','Recall','F1 macro'],
  ...resultados.map(v=>[nomesTeste[v.modelo],String(corretas(v)),pct(v.acuracia,2),pct(v.precisao_1,2),pct(v.recall_1,2),decimal(v.f1_macro)])],
  70,249,[313,143,183,175,154,172],59,19,{destaque:3});
anotar(7,[
  'Entre as redes de dois blocos, B, com taxa de '+taxa('B')+', superou C, com '+taxa('C')+', na validação. Por isso, B avançou junto com a floresta e a rede D. Os três modelos receberam as mesmas '+nTeste+' imagens de teste.',
  'O Random Forest acertou '+corretas(A)+', a rede B acertou '+corretas(B)+' e a D acertou '+corretas(D)+'. Isso dá '+pct(D.acuracia,2)+' de acurácia para a rede de três blocos, com '+diferenca+' acertos a mais que a floresta.',
  'Para entender a precisão, das '+(D.vp+D.fp)+' vezes que a rede D indicou desmate, '+D.vp+' estavam corretas. Para o recall, a pergunta muda. Dos '+D.suporte_1+' desmates que o RSDD registra no teste, quantos a rede encontrou? Foram '+D.vp+'.'
],[resumo,previsoes,'Diferença de acurácia em pontos percentuais calculada a partir dos acertos, antes do arredondamento. Precisão de Desmatada = VP/(VP + FP). Recall de Desmatada = VP/(VP + FN).']);

const pred=csv('resultados/teste.csv').filter(p=>p.modelo===main).sort((a,b)=>Number(a.point_id)-Number(b.point_id));
assert.equal(pred.length,nTeste);
const exemplos=['00','11','01','10'].map(padrao=>pred.find(p=>p.real+p.prevista===padrao));
assert.deepEqual(exemplos.map(p=>p.point_id),['12639','40','13958','2951'],
  'Os exemplos de teste mudaram. Revise a descrição das imagens e as capturas.');
const legendas=['Conservada','Desmatada','Falso positivo','Falso negativo'];
faixa(8,'Acertos e erros da CNN D',
  'A CNN indicou desmate por engano no ponto 13958 e deixou passar o desmate do ponto 2951.',
  ret(70,538,1140,140),18.5);
escrever(8,'MATRIZ DE CONFUSÃO',ret(70,178,532,46),18,{nome:'Panel heading',negrito:true,cor:azul});
escrever(8,'As colunas mostram a classe prevista pela CNN.',ret(70,227,540,43),17);
tabela(8,[['Referência','Conservada','Desmatada'],['Conservada',String(D.vn),String(D.fp)],['Desmatada',String(D.fn),String(D.vp)]],
  70,284,[171,175,178],60,17);
escrever(8,D.fp+' falsos positivos e '+D.fn+' falsos negativos.',ret(70,475,540,45),18);
escrever(8,'Escore para Desmatada entre parênteses',ret(635,169,595,39),16);
for(const [i,p] of exemplos.entries()) {
  const x=635+(i%2)*295, y=219+Math.floor(i/2)*165;
  const a=amostras.find(x=>x.sample_id===p.sample_id);
  assert.equal(a.label,p.real);
  await figura(8,caminho(a),legendas[i]+', ponto '+p.point_id,ret(x,y,138,138),true);
  escrever(8,'Ponto '+p.point_id+'\n('+decimal(p.score_1)+')',ret(x+151,y+1,143,61),15.5,{nome:'Identificador'});
  escrever(8,i<2?'Acerto\n'+legendas[i]:legendas[i].replace(' ','\n'),ret(x+151,y+65,141,68),16,
    {nome:'Resultado',cor:azul,negrito:true});
}
anotar(8,[
  'A matriz mostra os dois tipos de erro. As linhas indicam a classe do RSDD e as colunas, a resposta da rede.',
  'Na primeira linha, '+D.fp+' áreas conservadas receberam um alerta de desmate. São os falsos positivos. Na segunda, '+D.fn+' áreas desmatadas passaram despercebidas. São os falsos negativos.',
  'Vejam os dois exemplos de baixo. No ponto '+exemplos[2].point_id+', há uma diagonal entre uma região escura e outra clara. No ponto '+exemplos[3].point_id+', aparece uma faixa verde. É possível que o entorno confunda a rede, mas só olhando essas imagens não dá para saber a causa do erro.',
  'Vou abrir o primeiro desses erros no aplicativo.'
],[previsoes,manifesto,release,'docs/auditoria_revisao.json, faixas dos identificadores por classe.','Exemplos nos quatro grupos de previsão, da esquerda para a direita, de cima para baixo. '+exemplos.map(p=>p.sample_id).join(', ')+'.']);

const captura='../figuras/app_caso_03.png';
const imagem=await sharp(captura).metadata();
assert.equal(imagem.width,1180);
assert.equal(imagem.height,740);
faixa(9,'Demonstração da aplicação',
  'No ponto '+exemplos[2].point_id+', a CNN D indicou área desmatada. O RSDD registra uma área conservada.',ret(899,244,307,224),18);
await figura(9,captura,'Aplicação Streamlit com o falso positivo do ponto '+exemplos[2].point_id,ret(44,168,823,516));
escrever(9,'Caso 03',ret(899,181,300,59),24,{nome:'Panel heading',cor:azul,negrito:true});
escrever(9,'O escore '+decimal(exemplos[2].score_1)+' não representa uma probabilidade calibrada de acerto.',ret(899,489,307,168),17,{espaco:1.5,alinhamento:'left'});
anotar(9,[
  'Este é o aplicativo. A imagem pequena é o que a rede recebe. A maior é só uma ampliação para a gente enxergar os pixels.',
  'No caso um, a rede escolheu Conservada. Vou revelar a resposta do RSDD. As duas coincidem.',
  'Agora, o caso três. A rede indicou Desmatada com escore de '+decimal(exemplos[2].score_1)+', mas a referência é Conservada. É o falso positivo que vimos no slide anterior. Esse número não é uma garantia de acerto.',
  'No envio de arquivos, o leitor convertia imagens de dezesseis bits sem avisar. Agora o aplicativo confere o cabeçalho e só aceita oito bits por canal, como no treino.'
],['Aplicação local em app.py e inferencia.py. Captura real em figuras/app_caso_03.png. Roteiro em docs/demo.md. Validação dos PNGs em docs/revisao_critica.md.',previsoes]);

// Para explicar o limite do raio, escolhemos o par treino/teste mais próximo
// entre recortes que compartilham a mesma cena. A escolha não usa as previsões.
const cenaPorData=new Map(imagens.map(r=>[r.PointId+'_'+dataISO(r),r[revisao.campo_cena]]));
const cena=p=>cenaPorData.get(p.point_id+'_'+p.date);
const rad=n=>Number(n)*Math.PI/180;
function km(p,q) {
  const a=Math.sin(rad(p.latitude-q.latitude)/2)**2+
    Math.cos(rad(p.latitude))*Math.cos(rad(q.latitude))*Math.sin(rad(p.longitude-q.longitude)/2)**2;
  return 2*audit.raio_terra_km*Math.asin(Math.sqrt(a));
}
const casosTeste=amostras.filter(r=>r.split==='teste');
assert(amostras.every(p=>cena(p)));
const cenasTreino=new Set(treino.map(cena));
const emComum=casosTeste.filter(p=>cenasTreino.has(cena(p))).length;
assert.equal(emComum,revisao.recortes_teste_com_id_cena_no_treino);
let distancia=Infinity, parCena;
for (const t of treino) for (const u of casosTeste) {
  if (cena(t)!==cena(u)) continue;
  const d=km(t,u);
  if (d<distancia) { distancia=d; parCena=[t,u]; }
}
const [pt,pu]=parCena;
assert.equal(pt.date,pu.date);
assert(distancia>1 && pt.spatial_group_id!==pu.spatial_group_id);
titulos[10]='O que os '+corretas(D)+' acertos mostram?';
escrever(10,titulos[10],ret(448,74,796,77),32,{nome:'Title',negrito:true,cor:azul,alvo:porId(10,193)});
escrever(10,'Estes pontos ficam a '+decimal(distancia,2)+' km um do outro. Os dois recortes vêm da mesma cena de '+dataBR(pt.date)+'.',
  ret(448,155,759,82),18.5,{espaco:1.18,alinhamento:'left',alvo:porId(10,189)});
for(const [i,p] of parCena.entries()){
  const x=505+i*367;
  await figura(10,caminho(p),nomes[p.split]+', ponto '+p.point_id+' da cena '+cena(p),ret(x+32,251,187,187),true);
  escrever(10,nomes[p.split]+', ponto '+p.point_id,ret(x-13,445,278,41),17.5,
    {alinhamento:'center',nome:'Legenda do ponto',negrito:true});
}
escrever(10,'Em '+emComum+' dos '+nTeste+' recortes de teste, a cena já aparecia no treino. Falta avaliar a CNN em cenas inéditas.',ret(448,493,759,83),19,
  {espaco:1.2,alinhamento:'left',nome:'Alcance do teste'});
escrever(10,'Ventura et al. (2023), WCAMA. Breiman (2001), Machine Learning.\nPanacho Ferreira et al. (2025), RITA.',ret(448,582,775,53),14,{nome:'Referências',espaco:1.05});
anotar(10,[
  'A CNN de três blocos acertou '+corretas(D)+' dos '+nTeste+' recortes. Até onde dá para levar esse resultado?',
  'Estes dois pontos ajudam a entender o limite. Um entrou no treino e o outro no teste. A distância entre eles é de cerca de um quilômetro e cinquenta metros, acima do limite de um quilômetro. Eles ficaram em grupos diferentes. Só que os dois recortes vieram da mesma imagem maior do satélite. É isso que chamamos de cena.',
  'Quando conferi a origem das imagens, vi que '+emComum+' dos '+nTeste+' recortes de teste vieram de cenas que também aparecem no treino. A rede D foi a que mais acertou nesta amostra. O próximo passo seria testar em cenas inteiramente novas, de outros períodos. Obrigado.'
],[resumo,auditoria,manifesto,release,
  'Exemplo escolhido após a avaliação. Par treino/teste de menor distância entre os que compartilham a cena. '+pt.sample_id+' e '+pu.sample_id+', Earth Explorer '+cena(pt)+', distância haversine de '+decimal(distancia,6)+' km. A seleção do par não usa os rótulos ou os escores.',
  'As dificuldades de preparação, validação e upload estão descritas em docs/revisao_critica.md.',RSDD,WVC,
  'Programa do XIX WVC, sessão TS2 em 07/11/2024. https://www.wvc2024.ufv.br/program.html',
  'L. Breiman (2001). Random Forests. Machine Learning, 45, p. 5–32. https://doi.org/10.1023/A:1010933404324']);

// Última página de consulta. Sem imagens, rodapé nem fala cronometrada.
// Os quatro itens comuns são comparados por chave e destino. A aula inclui a leitura do WVC.
execFileSync(RUNTIME_PYTHON,['conferir.py','--bibliografia'],{stdio:'inherit'});
const bibliografia = Object.values(await json('apresentacao/referencias.json'));
function criarReferencias(destino) {
  const slide=destino.slides.add();
  slide.background.fill=branco;
  const caixa=(name,position)=>{
    return slide.shapes.add({name,geometry:'textbox',position,fill:'none',line:semLinha});
  };
  const titulo=caixa('Title',ret(65,34,1150,62));
  titulo.text='Referências';
  titulo.text.style={typeface:font,fontSize:'32pt',bold:true,color:azul,alignment:'left',
    verticalAlignment:'middle',insets:0,autoFit:'none',wrap:'none'};
  const corpo=caixa('Referências bibliográficas',ret(65,118,1150,568));
  const parags=[];
  for(const [inicio,italico,fim,url] of bibliografia) {
    const [par]=makeNativeBulletParagraphs([inicio+italico+fim],{
      marginLeftPoints:21,hangingPoints:20,spaceAfterPoints:0});
    par.paragraphStyle={bulletCharacter:'•',bulletSizePercent:110000};
    par.runs=[{run:inicio},{run:italico,style:{italic:true}},{run:fim}];
    parags.push(par,{marginLeft:par.marginLeft,indent:0,spaceBefore:150,spaceAfter:1420,
      runs:[{run:url,style:{color:azul,underline:'sng',fontSize:'17pt'},link:{uri:url,isExternal:true}}]});
  }
  parags.at(-1).spaceAfter=0;
  corpo.text=parags;
  corpo.text.style={typeface:font,fontSize:'19pt',color:preto,alignment:'left',verticalAlignment:'top',
    insets:0,autoFit:'none',wrap:'square',lineSpacing:1.05};
  for (const [,italico,,url] of bibliografia) {
    corpo.text.get(italico).italic=true;
    const link=corpo.text.get(url);
    link.link={uri:url,isExternal:true};
    link.color=azul;
    link.fontSize='17pt';
  }
}
criarReferencias(deck);
const avulso=Presentation.create({slideSize:{width:1280,height:720}});
criarReferencias(avulso);
const ficha=path.join(BUILD_DIR,'referencias-candidato.pptx');
await (await PresentationFile.exportPptx(avulso)).save(ficha);
await finalizePresentation({
  workspaceDir:process.cwd(),candidatePath:ficha,finalPath:path.join(plan,'Referencias.pptx'),
  explicitTotalSlideCount:1,pythonExecutable:RUNTIME_PYTHON,
  integrityValidatorPath:path.join(helpers,'inspect_presentation_package_integrity.py'),
  layoutValidatorPath:path.join(helpers,'inspect_presentation_layout_geometry.py'),
  layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry','--cover-role','none'],
  requiredNativeTableOwnerSlides:[],requiredNativeChartOwnerSlides:[],fontPolicy,verifyArtifactToolImport:true,
  receiptPath:path.join(BUILD_DIR,'validacao-referencias.json')
});

// Mesmas notas na apresentação editável e no roteiro para ensaio.
const total=sec.reduce((s,n)=>s+n,0);
assert.equal(total,13*60+30);
assert(total < 15*60);
const roteiro=['# '+titulos[1], '', 'Gabriel Almeida, PPGCOMP, Universidade Federal de Mato Grosso',
  '', '**Tempo previsto de 13 min 30 s** para a aula de 15/12/2026, incluindo a demonstração. O limite de 15 minutos deixa 1 min 30 s de margem. Os horários indicam o tempo acumulado. O slide 11 reúne as referências para consulta, sem tempo adicional de fala. A aula inclui Panacho Ferreira et al. (2025). O [artigo revisado](../artigo/README.md) discute dependência espacial com Karasiak et al. (2022).',
  '', 'Consulte as [perguntas para ensaio](../docs/perguntas.md) e abra a [demonstração](../docs/demo.md) antes de iniciar. Se o relógio já marcar 12 minutos ao chegar ao slide 9, use a captura do Caso 03, explique o falso positivo em 20 segundos e passe ao fechamento.', ''];
roteiro.push('## Controle de tempo', '', '| Slide | Início | Fim | Duração |', '|---|---:|---:|---:|');
let relogio=0;
for (const n of nota) {
  roteiro.push('| '+n.k+'. '+n.titulo+' | '+tempo(relogio)+' | '+tempo(relogio+sec[n.k])+' | '+tempo(sec[n.k])+' |');
  relogio+=sec[n.k];
}
roteiro.push('', 'Passe ao treinamento aos 6 minutos, mostre os resultados aos 8 e comece a demonstração aos 11. Explique as dificuldades quando aparecerem nos slides 3, 4 e 6. Guarde o último minuto para mostrar o limite do teste.', '');
for(const n of nota) {
  roteiro.push('## '+n.k+'. '+n.titulo,'','**'+n.duracao+'**','','*'+n.dica+'*','','### O que falar','',n.cues.join('\n\n'),'',
    '### Fontes da fala','',...n.sources.map(t=>'- '+t),'');
}
roteiro.push('## 11. Referências', '', 'Exiba a lista ao concluir a fala. Não é necessário ler as entradas em voz alta.', '', ...bibliografia.map(([a,b,c,u])=>'- '+a+'*'+b+'*'+c+' ['+u+']('+u+')'), '');
await fs.writeFile(path.join(plan,'roteiro.md'),roteiro.join('\n'));
await fs.writeFile(path.join(BUILD_DIR,'notas.json'),JSON.stringify(nota,null,2));
const draft=path.join(BUILD_DIR,'candidato.pptx');
await (await PresentationFile.exportPptx(deck)).save(draft);
execFileSync(RUNTIME_PYTHON,['dados_grafico.py',draft,fonteGrafico,font]);
const tabelas=[4,5,6,7,8];
await finalizePresentation({
  workspaceDir:process.cwd(), candidatePath:draft, finalPath:path.join(plan,'RSDD.pptx'),
  explicitTotalSlideCount:11, pythonExecutable:RUNTIME_PYTHON, sourceTemplatePath:src,
  integrityValidatorPath:path.join(helpers,'inspect_presentation_package_integrity.py'),
  layoutValidatorPath:path.join(helpers,'inspect_presentation_layout_geometry.py'),
  layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry',
    ...tabelas.flatMap(n=>['--require-native-table-slide',String(n)])],
  requiredNativeTableOwnerSlides:tabelas,requiredNativeChartOwnerSlides:[6],
  requiredEmbeddedWorkbookChartOwnerSlides:[6],
  fontPolicy,verifyArtifactToolImport:true,receiptPath:path.join(BUILD_DIR,'validacao.json')
});
