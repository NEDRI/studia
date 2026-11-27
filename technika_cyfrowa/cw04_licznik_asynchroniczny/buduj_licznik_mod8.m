function buduj_licznik_mod8()
%BUDUJ_LICZNIK_MOD8  Ćw. 4 – asynchroniczny licznik modulo 8 z przerzutników D.
%
%   Wyjście:  Licznik_async_mod8.slx  (format R2025a)
%             schematy/model.png       (schemat do sprawozdania)
%             schematy/przebiegi.png   (wykres czasowy C, Q0, Q1, Q2, stan)
%             wyniki_symulacji.md      (kolejne stany odczytane z symulacji)
%
%   Budowa: trzy przerzutniki D (Simulink Extras, zbocze narastające) w układzie
%   dwójki liczącej (D = !Q). Zegar C steruje tylko pierwszym przerzutnikiem,
%   każdy następny dostaje na wejście CLK wyjście !Q poprzedniego – zmienia
%   stan, gdy poprzedni przechodzi z 1 na 0. Licznik zlicza w górę 0..7.
%   Pojemność P = 8 = 2^3, więc licznik zeruje się sam po 8 impulsach
%   i nie potrzebuje bramki NAND (inaczej niż licznik mod 6 z instrukcji).

here   = fileparts(mfilename('fullpath'));
final  = fullfile(here,'Licznik_async_mod8.slx');
pngDir = fullfile(here,'schematy');
work   = fullfile(tempdir,'licznik_mod8_build');
if exist(work,'dir'), rmdir(work,'s'); end
mkdir(work);  if ~exist(pngDir,'dir'), mkdir(pngDir); end
Simulink.fileGenControl('set','CacheFolder',work,'CodeGenFolder',work);
load_system('simulink');  load_system('simulink_extras');

mdl = 'Licznik_async_mod8';
if bdIsLoaded(mdl), close_system(mdl,0); end
new_system(mdl);
set_param(mdl, 'Solver','FixedStepDiscrete', 'FixedStep','0.01', 'StopTime','20', ...
          'SignalLogging','on', 'SignalLoggingName','logsout');

%% Zegar C: prostokąt 1 Hz, wypełnienie 50 %, pierwsze zbocze narastające w t = 0,5 s
add_block('simulink/Sources/Pulse Generator', [mdl '/Zegar C'], ...
          'Period','1', 'PulseWidth','50', 'PhaseDelay','0.5', 'Amplitude','1', ...
          'Position',[30 80 70 120]);
add_block('simulink/Signal Attributes/Data Type Conversion', [mdl '/C'], ...
          'OutDataTypeStr','boolean', 'Position',[110 85 150 115]);
polacz(mdl,'Zegar C',1,'C',1);

% !CLR = 1 (zerowanie nieaktywne)
add_block('simulink/Sources/Constant', [mdl '/!CLR = 1'], 'Value','1', ...
          'OutDataTypeStr','boolean', 'Position',[110 260 150 290]);

%% Trzy przerzutniki D
ff = {'FF0','FF1','FF2'};
for i = 1:3
    x = 230 + (i-1)*230;
    add_block('simulink_extras/Flip Flops/D Flip-Flop', [mdl '/' ff{i}], ...
              'Position',[x 70 x+70 190]);
    polacz(mdl, ff{i}, 2, ff{i}, 1);              % D = !Q  (dwójka licząca)
    polacz(mdl, '!CLR = 1', 1, ff{i}, 3);
    if i == 1
        polacz(mdl, 'C', 1, ff{i}, 2);            % zegar tylko do FF0
    else
        polacz(mdl, ff{i-1}, 2, ff{i}, 2);        % CLK = !Q poprzedniego
    end
end

%% Wyjścia Q0..Q2, wartość dziesiętna, Display i Scope
q = {'Q0','Q1','Q2'};
for i = 1:3
    x = 230 + (i-1)*230;
    add_block('simulink/Signal Attributes/Data Type Conversion', [mdl '/' q{i}], ...
              'OutDataTypeStr','double', 'Position',[x+110 300 x+150 330]);
    polacz(mdl, ff{i}, 1, q{i}, 1);
    ph = get_param([mdl '/' ff{i}],'PortHandles');
    set_param(ph.Outport(1), 'DataLogging','on', 'DataLoggingNameMode','Custom', ...
              'DataLoggingName', q{i});
end
phC = get_param([mdl '/C'],'PortHandles');
set_param(phC.Outport(1), 'DataLogging','on', 'DataLoggingNameMode','Custom', ...
          'DataLoggingName','C');

add_block('simulink/Signal Routing/Mux', [mdl '/Mux Q'], 'Inputs','3', ...
          'Position',[880 290 885 410], 'ShowName','off');
add_block('simulink/Math Operations/Gain', [mdl '/Waga 1 2 4'], 'Gain','[1 2 4]', ...
          'Multiplication','Matrix(K*u)', 'Position',[930 330 980 370]);
add_block('simulink/Sinks/Display', [mdl '/Stan licznika'], ...
          'Position',[1030 330 1110 370]);
add_block('simulink/Signal Routing/Mux', [mdl '/Mux Scope'], 'Inputs','5', ...
          'Position',[1030 440 1035 560], 'ShowName','off');
add_block('simulink/Sinks/Scope', [mdl '/Przebiegi'], 'Position',[1080 480 1110 520]);
add_block('simulink/Signal Attributes/Data Type Conversion', [mdl '/C double'], ...
          'OutDataTypeStr','double', 'Position',[930 445 970 475], 'ShowName','off');
for i = 1:3, polacz(mdl, q{i}, 1, 'Mux Q', i); end
polacz(mdl, 'Mux Q', 1, 'Waga 1 2 4', 1);
polacz(mdl, 'Waga 1 2 4', 1, 'Stan licznika', 1);
polacz(mdl, 'C', 1, 'C double', 1);
polacz(mdl, 'C double', 1, 'Mux Scope', 1);
for i = 1:3, polacz(mdl, q{i}, 1, 'Mux Scope', i+1); end
polacz(mdl, 'Waga 1 2 4', 1, 'Mux Scope', 5);
phS = get_param([mdl '/Waga 1 2 4'],'PortHandles');
set_param(phS.Outport(1), 'DataLogging','on', 'DataLoggingNameMode','Custom', ...
          'DataLoggingName','stan');

a = Simulink.Annotation([mdl '/opis']);
a.Text = sprintf(['Licznik asynchroniczny modulo 8 (3 przerzutniki D, zbocze narastające).\n' ...
                  'FFi: D = !Qi (dwójka licząca), CLK(FF0) = C, CLK(FFi) = !Q(i-1).\n' ...
                  'Stan = Q0 + 2·Q1 + 4·Q2  →  0, 1, 2, …, 7, 0, …']);
a.HorizontalAlignment = 'left';
a.Position = [30 -40 700 10];

save_system(mdl, fullfile(work,[mdl '.slx']));

%% Symulacja i weryfikacja
out = sim(mdl);
t  = out.logsout.getElement('C').Values.Time;
C  = double(out.logsout.getElement('C').Values.Data);
Q  = zeros(numel(t),3);
for i = 1:3, Q(:,i) = double(out.logsout.getElement(q{i}).Values.Data); end
S  = Q*[1;2;4];

% stan po każdym zboczu narastającym zegara (próbka 0,25 s po zboczu)
tz = 0.5:1:19.5;
stany = interp1(t, S, tz + 0.25, 'previous');
oczek = mod(1:numel(tz), 8);
ok = isequal(stany(:)', oczek);
fprintf('Stany po kolejnych impulsach: %s\n', mat2str(stany(:)'));
fprintf('Weryfikacja: %s\n', tern(ok,'OK – licznik liczy 1,2,...,7,0,...','BŁĄD'));

fid = fopen(fullfile(here,'wyniki_symulacji.md'),'w','n','UTF-8');
fprintf(fid,'# Wyniki symulacji – licznik asynchroniczny modulo 8\n\n');
fprintf(fid,'Model `Licznik_async_mod8.slx`, czas 20 s, zegar 1 Hz (zbocza narastające w t = 0,5; 1,5; … s).\n\n');
fprintf(fid,'| Impuls | t [s] | Q2 | Q1 | Q0 | Stan (dziesiętnie) |\n|---|---|---|---|---|---|\n');
fprintf(fid,'| 0 (start) | 0,00 | 0 | 0 | 0 | 0 |\n');
for k = 1:numel(tz)
    i = find(t <= tz(k)+0.25, 1, 'last');
    fprintf(fid,'| %d | %.2f | %d | %d | %d | %d |\n', k, tz(k), Q(i,3), Q(i,2), Q(i,1), S(i));
end
fprintf(fid,'\n**Wynik kontroli: %s**\n', tern(ok, ...
    'stany zgodne z oczekiwanym ciągiem 0, 1, 2, …, 7, 0 – licznik zlicza modulo 8', ...
    'BŁĄD – stany niezgodne z ciągiem modulo 8'));
fclose(fid);

%% Wykres czasowy
f = figure('Visible','off','Position',[100 100 900 560]);
try, theme(f,'light'); catch, end
syg = {C, Q(:,1), Q(:,2), Q(:,3)};  et = {'C','Q0','Q1','Q2'};
for i = 1:4
    subplot(5,1,i); stairs(t, syg{i}, 'LineWidth',1.4); ylim([-0.2 1.2]);
    ylabel(et{i}); set(gca,'YTick',[0 1]); grid on; xlim([0 20]);
end
subplot(5,1,5); stairs(t, S, 'LineWidth',1.4); ylim([-0.5 7.5]);
ylabel('stan'); xlabel('t [s]'); set(gca,'YTick',0:7); grid on; xlim([0 20]);
sgtitle('Licznik asynchroniczny modulo 8 – przebiegi czasowe');
exportgraphics(f, fullfile(pngDir,'przebiegi.png'), 'Resolution',150);
close(f);

%% Schemat, zapis do R2025a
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
