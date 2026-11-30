
function U= fatmosmapa(parametro, X,Y,Z, LonLat, lugar, mapa, titulo)
Lon= LonLat(1); Lat= LonLat(2);
  switch parametro
    case 1
      Vc= [400 1100];
      vlin1= [500 600 700 800 900 1000]; vlin2= [550 650 750 850 950];
      %cabeca= ['surface pressure hPa -  month ' messtr];
    case 2
      Vc=[.20 .40];
      vlin1= [.20 .25 .30]; vlin2= [.225 .275 .325];
      %cabeca= ['ozone column  cm-atm -  month ' messtr];
    case 3
      Vc= [0 6];
      vlin1= [1 2 3 4 5 6]; vlin2= [.5 1.5 2.5 3.5 4.5 5 5.5];
      %cabeca= ['precipitable water gcm-2 - month ' messtr];
    case 4
      Vc= [400 1100];
      vlin1= [500 600 700 800]; vlin2= [550 650 750 850];
      %cabeca= ['weighted pressure hPa -  month ' messtr];
  endswitch

  figure(parametro); clf
  colormap(jet);
  gris= .6*[1 1 1]; gris2= .8*[1 1 1];
  pcolor(X, Y, Z); hold on
  shading flat
  colorbar
  [C, h]= contour(X,Y,Z, vlin1, '-w', 'LineWidth', 2, 'showtext', 'on'); hold on
  clabel(C,h, vlin1, 'backgroundcolor', gris2);
  contour(X,Y,Z, vlin2, '-w', 'LineWidth', 1); hold on

  plot(Lon,Lat, 'sk', 'MarkerFaceColor', 'w'); hold on
     Zp= interp2(X,Y,Z, Lon, Lat);
     sitio= [lugar ' - ' num2str(Zp)];
  text(Lon-.5, Lat-.5, sitio, 'FontSize', 12, 'Color', 'k'); hold on

  plot(mapa(:,1), mapa(:,2), '-', 'Color', gris); hold on
  title(titulo, 'FontSize', 12);
  caxis(Vc);
  DVo= 5*[-1 +1 -1 +1];  %graus em torno do local
  Vo= [Lon Lon Lat Lat];
  axis(Vo+DVo)

  U=1;

  endfunction
