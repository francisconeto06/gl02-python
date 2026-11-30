%Mostra locais envolvidos

function U= fMostraLocais(S20)

  mapa= load('Americas0.txt');
  Lista= load('AListaUnicaCompleta_202506.txt');

  S= zeros(20,2);
  for i=1:20
    t= find(Lista(:,1)==S20(i));
    S(i,:)= [Lista(t,3), Lista(t,2)];
  endfor
  V= [-60 -44 -35 -15];

  arqGL= 'DADOS\GL2019INMET.txt';
  X= load(arqGL);
  IDs= X(1,5:end); NIDs= length(IDs);
  L= zeros(NIDs,2);
  for i=1:NIDs
    t= find(Lista(:,1)==IDs(i));
    L(i,:)= [Lista(t,3), Lista(t,2)];;
  endfor


  figure(1); clf
  plot(mapa(:,1), mapa(:,2), '-k'); hold on
  q1= plot(S(:,1), S(:,2), 'sr', 'MarkerSize', 3, 'MarkerFaceColor', 'r'); hold on
  plot(L(:,1), L(:,2), 'sk', 'MarkerSize', 3); hold on
  legend([q1], 'grupo IDsite 1 a 20', 'Location', 'SouthEast');
  title('Estacoes INMET / Lista 202506');
  axis(V)
U=1;
endfunction

