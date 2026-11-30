%conjunto de sites para grafico ciclo diario GL0.2

function Geografia= fGeo(nfig, Lista, site0, ID, sitestr, mapa, Vrec);
%distribuicao geografica de locais
  gris= .6*[1 1 1];

disp(['mapa nnfig=' num2str(nfig)]) ;

figure(nfig); clf
plot(mapa(:,1), mapa(:,2), '-', 'Color', gris); hold on
Nsites= length(ID);
for nsite= 1:Nsites
  site= ID(nsite);
  IDLista= Lista(:,1);
  geo= Lista(IDLista==site, :);
  lat= geo(2); lon= geo(3);
  OK= (lat>Vrec(3))*(lat<Vrec(4))*(lon>Vrec(1))*(lon<Vrec(2));
  if OK==1
    longitude=lon; latitude= lat;
    plot(longitude, latitude, 'sr', 'MarkerFaceColor','r', 'MarkerSize', 2); hold on
    nome= char(sitestr(nsite));
    dx= 0.10; dy=0;
    if nsite== site0
      plot(longitude, latitude, 'sk', 'MarkerFaceColor','g', 'MarkerSize', 4); hold on
    endif
      switch nsite
        case 1
          dx= -.2; dy= -.3;
        case 37
          dx=-1; dy= -.30;
        case 10
          dx=-1.3; dy=+.20;
        case 7
          dx=  -.1; dy= +.2;
        case 13
          dx=-.5; dy= +0.2;
        case 16
          dx=-1; dy=0;
        case 18
          dx= -.5; dy= +.3;
        case 39
          dx= -.5; dy= -.3;
        case 40
          dx= -.5; dy= -.4;
        case 41
          dx= -.5; dy= +.4;
      endswitch
    text(longitude+dx, latitude+ dy, nome, 'FontSize', 8); hold on
  endif
endfor

axis(Vrec);

Geografia= 1;
endfunction


