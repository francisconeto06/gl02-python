    function astro= fastrododia(anomesdia)
    %versao corrigida abril 2017
    % calcula declinacao (radianos)e equacao do tempo (horas)
    %a partir da data anomesdia [yyyymmdd]
    dia0= [0 31 59 90 120 151 181 212 243 273 304 334];
    diasdoano= 365;
    ano= floor(anomesdia/10000); mesdia= mod(anomesdia,10000);
    mes= floor(mesdia/100); dia= mod(mesdia,100);
    if mod(ano,4)==0
        dia0= dia0 + [0 0 1 1 1 1 1 1 1 1 1 1];
        diasdoano= diasdoano+1;
    end
    diajul= dia0(mes)+ dia;
    teta = 2 * pi * (diajul-1) / diasdoano;  %radianos
    delta = .006918 - .399912 * cos(teta) + .070257 * sin(teta) -  ...
       .006758 * cos(2 * teta) + .000907 * sin(2 * teta) -  ...
       .002697 * cos(3 * teta) + .00148 * sin(3 * teta); %radianos
    dtempo= .000075 + .001868* cos(teta) - .032077* sin(teta) - ...
        .014615 * cos(2 * teta) - .040849* sin(2*teta); %radianos
    dt= dtempo*180/(pi*15); %horas

    r2sun = 1.00011 + .034221 * cos(teta) + .000128 * sin(teta) +...
        0.000719* cos(2*teta) + 0.000077* sin(2*teta);
    %algoritmo corrigido - Paltridge & Platt 1976
    %r2sun= (Do/D)^2
    astro= [delta; dt; r2sun];

    endfunction
