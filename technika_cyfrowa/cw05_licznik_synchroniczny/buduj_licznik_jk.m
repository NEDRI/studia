function buduj_licznik_jk()
%BUDUJ_LICZNIK_JK  Ćw. 5 – licznik synchroniczny z przerzutników JK wg grafu
%   13 -> 5 -> 7 -> 9 -> 11 -> 13 -> ...
%
%   Wyjście:  Licznik_sync_JK.slx    (format R2025a)
%             schematy/model.png      (schemat do sprawozdania)
%             schematy/przebiegi.png  (wykres czasowy)
%             wyniki_symulacji.md     (kolejne stany odczytane z symulacji)
%
%   Kody stanów z grafu (Q2 Q1 Q0): 13=000, 5=001, 7=010, 9=011, 11=100,
%   czyli przerzutniki liczą 0,1,2,3,4,0,... (modulo 5).
%   Funkcje wzbudzeń (wyprowadzenie w ODPOWIEDZI.md):
%       J0 = !Q2      K0 = 1
%       J1 = Q0       K1 = Q0
%       J2 = Q1·Q0    K2 = 1
%   Wyjścia (liczba 4-bitowa Y3 Y2 Y1 Y0):
%       Y3 = Q1 XNOR Q0     Y2 = !(Q2 + Q1·Q0)
%       Y1 = Q2 + Q1·!Q0    Y0 = 1
%   Przerzutniki JK z Simulink Extras reagują na zbocze OPADAJĄCE zegara.

here   = fileparts(mfilename('fullpath'));
final  = fullfile(here,'Licznik_sync_JK.slx');
pngDir = fullfile(here,'schematy');
work   = fullfile(tempdir,'licznik_jk_build');
if exist(work,'dir'), rmdir(work,'s'); end
mkdir(work);  if ~exist(pngDir,'dir'), mkdir(pngDir); end
Simulink.fileGenControl('set','CacheFolder',work,'CodeGenFolder',work);
load_system('simulink');  load_system('simulink_extras');
JK = sprintf('simulink_extras/Flip Flops/J-K\nFlip-Flop');
LO = 'simulink/Logic and Bit Operations/Logical Operator';

mdl = 'Licznik_sync_JK';
if bdIsLoaded(mdl), close_system(mdl,0); end
new_system(mdl);
set_param(mdl, 'Solver','FixedStepDiscrete', 'FixedStep','0.01', 'StopTime','12', ...
          'SignalLogging','on', 'SignalLoggingName','logsout');

%% Zegar: 1 Hz, wypełnienie 50 %; zbocza opadające w t = 1, 2, 3, ... s
add_block('simulink/Sources/Pulse Generator', [mdl '/Zegar'], ...
          'Period','1', 'PulseWidth','50', 'PhaseDelay','0.5', ...
          'Position',[20 330 60 370]);
add_block('simulink/Signal Attributes/Data Type Conversion', [mdl '/CLK'], ...
          'OutDataTypeStr','boolean', 'Position',[90 335 130 365]);
polacz(mdl,'Zegar',1,'CLK',1);
add_block('simulink/Sources/Constant', [mdl '/1'], 'Value','1', ...
          'OutDataTypeStr','boolean', 'Position',[90 60 120 90]);

%% Przerzutniki
for i = 0:2
    x = 330 + i*260;
    n = sprintf('JK%d', i);
    add_block(JK, [mdl '/' n], 'initial_condition','0', 'Position',[x 230 x+70 350]);
    polacz(mdl,'CLK',1,n,2);                      % wspólny zegar = synchronicznie
end

%% Bramki wzbudzeń
add_block(LO, [mdl '/AND J2'], 'Operator','AND', 'Inputs','2', 'IconShape','distinctive', ...
          'Position',[780 120 810 160]);
% J0 = !Q2 (wyjście !Q przerzutnika JK2), K0 = 1
polacz(mdl,'JK2',2,'JK0',1);   polacz(mdl,'1',1,'JK0',3);
% J1 = K1 = Q0
polacz(mdl,'JK0',1,'JK1',1);   polacz(mdl,'JK0',1,'JK1',3);
% J2 = Q1·Q0, K2 = 1
polacz(mdl,'JK1',1,'AND J2',1); polacz(mdl,'JK0',1,'AND J2',2);
polacz(mdl,'AND J2',1,'JK2',1); polacz(mdl,'1',1,'JK2',3);

%% Układ wyjściowy Y3..Y0
yb = 470;
add_block(LO, [mdl '/Y3 = Q1 XNOR Q0'], 'Operator','NXOR', 'Inputs','2', ...
          'IconShape','distinctive', 'AllPortsSameDT','off', 'Position',[420 yb 450 yb+40]);
add_block(LO, [mdl '/Q1·Q0'], 'Operator','AND', 'Inputs','2', ...
          'IconShape','distinctive', 'AllPortsSameDT','off', 'Position',[560 yb 590 yb+40]);
add_block(LO, [mdl '/Y2 = NOR(Q2, Q1·Q0)'], 'Operator','NOR', 'Inputs','2', ...
          'IconShape','distinctive', 'AllPortsSameDT','off', 'Position',[680 yb 710 yb+40]);
add_block(LO, [mdl '/Q1·!Q0'], 'Operator','AND', 'Inputs','2', ...
          'IconShape','distinctive', 'AllPortsSameDT','off', 'Position',[560 yb+110 590 yb+150]);
add_block(LO, [mdl '/Y1 = Q2 + Q1·!Q0'], 'Operator','OR', 'Inputs','2', ...
          'IconShape','distinctive', 'AllPortsSameDT','off', 'Position',[680 yb+110 710 yb+150]);
polacz(mdl,'JK1',1,'Y3 = Q1 XNOR Q0',1);  polacz(mdl,'JK0',1,'Y3 = Q1 XNOR Q0',2);
polacz(mdl,'JK1',1,'Q1·Q0',1);            polacz(mdl,'JK0',1,'Q1·Q0',2);
polacz(mdl,'JK2',1,'Y2 = NOR(Q2, Q1·Q0)',1); polacz(mdl,'Q1·Q0',1,'Y2 = NOR(Q2, Q1·Q0)',2);
polacz(mdl,'JK1',1,'Q1·!Q0',1);           polacz(mdl,'JK0',2,'Q1·!Q0',2);
polacz(mdl,'JK2',1,'Y1 = Q2 + Q1·!Q0',1); polacz(mdl,'Q1·!Q0',1,'Y1 = Q2 + Q1·!Q0',2);
add_block('simulink/Sources/Constant', [mdl '/Y0 = 1'], 'Value','1', ...
          'OutDataTypeStr','boolean', 'Position',[690 yb+200 720 yb+230]);

%% Lampki (Display) Y3..Y0 i liczba dziesiętna
yNames = {'Y3 = Q1 XNOR Q0','Y2 = NOR(Q2, Q1·Q0)','Y1 = Q2 + Q1·!Q0','Y0 = 1'};
yTag   = {'Y3','Y2','Y1','Y0'};
for k = 1:4
    c = [mdl '/' yTag{k} ' dbl'];
    add_block('simulink/Signal Attributes/Data Type Conversion', c, ...
              'OutDataTypeStr','double', 'ShowName','off', ...
              'Position',[860 yb-40+70*k 900 yb-10+70*k]);
    polacz(mdl, yNames{k}, 1, [yTag{k} ' dbl'], 1);
    add_block('simulink/Sinks/Display', [mdl '/' yTag{k}], ...
              'Position',[960 yb-40+70*k 1020 yb-10+70*k]);
    polacz(mdl, [yTag{k} ' dbl'], 1, yTag{k}, 1);
    ph = get_param([mdl '/' yNames{k}],'PortHandles');
    set_param(ph.Outport(1), 'DataLogging','on', 'DataLoggingNameMode','Custom', ...
              'DataLoggingName', yTag{k});
end
add_block('simulink/Signal Routing/Mux', [mdl '/Mux Y'], 'Inputs','4', 'ShowName','off', ...
          'Position',[1080 yb+30 1085 yb+290]);
for k = 1:4, polacz(mdl, [yTag{k} ' dbl'], 1, 'Mux Y', k); end
add_block('simulink/Math Operations/Gain', [mdl '/Waga 8 4 2 1'], 'Gain','[8 4 2 1]', ...
          'Multiplication','Matrix(K*u)', 'Position',[1130 yb+140 1180 yb+180]);
add_block('simulink/Sinks/Display', [mdl '/Liczba Y (dziesiętnie)'], ...
          'Position',[1230 yb+140 1310 yb+180]);
polacz(mdl,'Mux Y',1,'Waga 8 4 2 1',1);
polacz(mdl,'Waga 8 4 2 1',1,'Liczba Y (dziesiętnie)',1);
phY = get_param([mdl '/Waga 8 4 2 1'],'PortHandles');
set_param(phY.Outport(1), 'DataLogging','on', 'DataLoggingNameMode','Custom', ...
          'DataLoggingName','Y');

% logowanie Q0..Q2 i zegara
for i = 0:2
    ph = get_param(sprintf('%s/JK%d',mdl,i),'PortHandles');
    set_param(ph.Outport(1), 'DataLogging','on', 'DataLoggingNameMode','Custom', ...
              'DataLoggingName', sprintf('Q%d',i));
end
ph = get_param([mdl '/CLK'],'PortHandles');
set_param(ph.Outport(1), 'DataLogging','on', 'DataLoggingNameMode','Custom', ...
          'DataLoggingName','CLK');

a = Simulink.Annotation([mdl '/opis']);
a.Text = sprintf(['Licznik synchroniczny JK wg grafu 13 → 5 → 7 → 9 → 11 → 13 …\n' ...
    'Kody stanów Q2Q1Q0: 13=000, 5=001, 7=010, 9=011, 11=100\n' ...
    'J0 = !Q2, K0 = 1;  J1 = K1 = Q0;  J2 = Q1·Q0, K2 = 1\n' ...
    'Y3 = Q1 XNOR Q0;  Y2 = !(Q2 + Q1·Q0);  Y1 = Q2 + Q1·!Q0;  Y0 = 1']);
a.HorizontalAlignment = 'left';
a.Position = [180 -60 900 20];

save_system(mdl, fullfile(work,[mdl '.slx']));

%% Symulacja i weryfikacja
out = sim(mdl);
g  = @(n) double(out.logsout.getElement(n).Values.Data);
t  = out.logsout.getElement('CLK').Values.Time;
CLK = g('CLK');  Q = [g('Q0') g('Q1') g('Q2')];  Yb = [g('Y3') g('Y2') g('Y1') ones(size(CLK))];   % Y0 = stała 1
Y  = g('Y');
tz = 1:11;                                   % zbocza opadające
iS = arrayfun(@(tt) find(t <= tt+0.25,1,'last'), [0 tz]);
seq = Y(iS)';
oczek = repmat([13 5 7 9 11], 1, 3);  oczek = oczek(1:numel(seq));
ok = isequal(seq, oczek);
fprintf('Ciąg Y: %s\n', mat2str(seq));
fprintf('Weryfikacja: %s\n', tern(ok,'OK – 13,5,7,9,11,13,...','BŁĄD'));

% Samostartowość: stany nieużywane 5,6,7 (101,110,111) -> po ilu taktach w cyklu
ss = '';
for s0 = 5:7
    q = bitget(s0,1:3);  tr = s0;
    for k = 1:3
        J = [~q(3), q(1), q(2)&&q(1)];  K = [1, q(1), 1];
        q = double((J & ~q) | (~K & q));
        tr(end+1) = q*[1;2;4]; %#ok<AGROW>
        if tr(end) <= 4, break; end
    end
    ss = [ss sprintf('| %s (%d) | %s |\n', dec2bin(s0,3), s0, ...
          strjoin(arrayfun(@(v) dec2bin(v,3), tr, 'UniformOutput',false), ' → '))]; %#ok<AGROW>
end

fid = fopen(fullfile(here,'wyniki_symulacji.md'),'w','n','UTF-8');
fprintf(fid,'# Wyniki symulacji – licznik synchroniczny JK (13 → 5 → 7 → 9 → 11)\n\n');
fprintf(fid,'Model `Licznik_sync_JK.slx`, zegar 1 Hz, przerzutniki przełączają się na zboczu opadającym (t = 1, 2, 3, … s).\n\n');
fprintf(fid,'| Takt | t [s] | Q2 | Q1 | Q0 | Y3 | Y2 | Y1 | Y0 | Y (dziesiętnie) |\n|---|---|---|---|---|---|---|---|---|---|\n');
for k = 1:numel(iS)
    i = iS(k);
    fprintf(fid,'| %d | %.2f | %d | %d | %d | %d | %d | %d | %d | %d |\n', k-1, t(i), ...
            Q(i,3), Q(i,2), Q(i,1), Yb(i,1), Yb(i,2), Yb(i,3), Yb(i,4), Y(i));
end
fprintf(fid,'\n**Wynik kontroli: %s**\n\n', tern(ok, ...
    'ciąg wyjść 13, 5, 7, 9, 11, 13, … zgodny z grafem', 'BŁĄD – ciąg niezgodny z grafem'));
fprintf(fid,'## Stany nieużywane (obliczone z funkcji wzbudzeń)\n\n| Stan początkowy | Kolejne stany |\n|---|---|\n%s', ss);
fprintf(fid,'\nKażdy stan nieużywany przechodzi w jednym takcie do stanu z cyklu – licznik jest samostartujący.\n');
fclose(fid);

%% Wykres
f = figure('Visible','off','Position',[100 100 900 600]);
try, theme(f,'light'); catch, end
syg = {CLK, Q(:,1), Q(:,2), Q(:,3)};  et = {'CLK','Q0','Q1','Q2'};
for i = 1:4
    subplot(5,1,i); stairs(t, syg{i}, 'LineWidth',1.4); ylim([-0.2 1.2]);
    ylabel(et{i}); set(gca,'YTick',[0 1]); grid on; xlim([0 12]);
end
subplot(5,1,5); stairs(t, Y, 'LineWidth',1.4); ylim([3 15]);
ylabel('Y'); xlabel('t [s]'); set(gca,'YTick',[5 7 9 11 13]); grid on; xlim([0 12]);
sgtitle('Licznik synchroniczny JK: 13 → 5 → 7 → 9 → 11');
exportgraphics(f, fullfile(pngDir,'przebiegi.png'), 'Resolution',150);
close(f);

print(['-s' mdl], '-dpng', fullfile(pngDir,'model.png'));
if exist(final,'file'), delete(final); end
Simulink.exportToVersion(mdl, final, 'R2025a');
close_system(mdl, 0);
fprintf('Zapisano %s (R2025a)\n', final);
if ~ok, error('Weryfikacja nie przeszła'); end
end

function polacz(sys, a, pa, b, pb)
ha = get_param([sys '/' a],'PortHandles');  hb = get_param([sys '/' b],'PortHandles');
add_line(sys, ha.Outport(pa), hb.Inport(pb), 'autorouting','smart');
end

function s = tern(c, a, b)
if c, s = a; else, s = b; end
end
