%funcao EscolhaLocal

function [geo, lugar]= fEscolhaLocal(opmapa, mapa)
  arq= 'AListaUnicaCompleta_202506A.txt';
  Lista=load(arq);

% -------- locais ---
ID1 =[29000; 29002; 29005; 29027; 29004;
    33741; 29023; 33745; 33748; 33706;
    29101; 29100; 29103; 29104; 29106;
    29254; 29256; 29252; 29255; 29251;
    29701; 29703; 29707; 29709; 29711;
    30403; 30288; 29968; 30234; 30393;
    30290; 29167; 29907; 29905; 30229;
    29055; 29042; 29279; 29280; 29292;
    29293; 29291; 29254; 30332; 33742;
    33748];


sitestr= ...
  {'01. Lujan'; '02. BAires'; '03. Salta'; '04. ElRosal'; '05. SMTucuman'; ...
   '06. Pilar'; '07. LaQuiaca'; '08. Neuquen'; '09. CRivadavia'; '10. Reconquista'; ...
   '11. Uyuni'; '12. Potosi'; '13. LaPaz'; '14. SCruzSierra'; '15. Coroico'; ...
   '16. Arica'; '17. Copiapo'; '18. Valparaiso'; '19. Valdivia'; '20. PMontt'; ...
   '21. Huancayo'; '22. Arequipa'; '23. Lima'; '24. Abancay'; '25. Ayaviri'; ...
   '26. PAlegre'; '27. Florianopolis'; '28. CPaulista'; '29. Brasilia'; '30. Petrolina'; ...
   '31. Fortaleza'; '32. Manacapuru'; '33. Cuiaba'; '34. RBranco'; '35. Bauru'; ...
   '36. ColalaodelValle'; '37. LasNubes'; '38. Camar'; '39. AltosLaPortada'; ...
   '40. LlutaBajo'; '41. LlutaMedio'; '42. LlutaAlto'; '43. Arica'; '44. JPessoa'; ...
   '45. Mendoza'; '46. CRivadavia'};

   disp(sitestr)
   nsite= input('escolha nsite >0: ');
   lugar1= char(sitestr(nsite));
   lugar= lugar1(5:end);
   ID= ID1(nsite);
   geo= Lista(Lista==ID, :);
% -------- figuras opcionais

if opmapa>0
  for nnfig= 1:3
   switch nnfig
    case 1
      Vrec= [-80 -60 -30 -10];  %area NOA e Chile norte
    case 2
      Vrec= [-75 -50 -46 -30];  %area AmSul subtropical
    case 3
      Vrec= [-70 -32 -32 +0];   %area Amazon + Leste Brasil
  endswitch

  Geografia= fGeo(nnfig+20, Lista, nsite, ID1, sitestr, mapa, Vrec);
  endfor
endif

endfunction
% ===========================================================
