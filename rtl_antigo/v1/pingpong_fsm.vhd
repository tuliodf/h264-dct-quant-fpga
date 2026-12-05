library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity pingpong_fsm is
  port (
    clk, rst : in  std_logic;
    in_valid : in  std_logic;
    in_ready : out std_logic;
    escreve  : out std_logic;
    wbank    : out natural range 0 to 1;
    wrow     : out unsigned(1 downto 0);
    le       : out std_logic;
    rbank    : out natural range 0 to 1;
    rcol     : out unsigned(1 downto 0)
  );
end entity;

architecture rtl of pingpong_fsm is
  type estado_t is (VAZIO, UM_CHEIO, DOIS_CHEIOS);
  signal estado : estado_t := VAZIO;
  signal wb, rb : natural range 0 to 1 := 0;
  signal wr, rc : unsigned(1 downto 0) := "00";
  signal ready, escreve_i, le_i, enche, libera : std_logic;
begin
  ready     <= '0' when estado = DOIS_CHEIOS else '1';
  le_i      <= '0' when estado = VAZIO else '1';
  escreve_i <= in_valid and ready;
  enche     <= escreve_i when wr = 3 else '0';
  libera    <= le_i when rc = 3 else '0';

  in_ready <= ready;  escreve <= escreve_i;  le <= le_i;
  wbank <= wb;  wrow <= wr;  rbank <= rb;  rcol <= rc;

  process (clk)
  begin
    if rising_edge(clk) then
      if rst = '1' then
        estado <= VAZIO;
        wb <= 0; rb <= 0; wr <= "00"; rc <= "00";
      else
        case estado is
          when VAZIO =>
            if enche = '1' then estado <= UM_CHEIO; end if;
          when UM_CHEIO =>
            if enche = '1' and libera = '0' then
              estado <= DOIS_CHEIOS;
            elsif libera = '1' and enche = '0' then
              estado <= VAZIO;
            end if;
          when DOIS_CHEIOS =>
            if libera = '1' then estado <= UM_CHEIO; end if;
        end case;

        if escreve_i = '1' then
          wr <= wr + 1;
          if wr = 3 then wb <= 1 - wb; end if;
        end if;
        if le_i = '1' then
          rc <= rc + 1;
          if rc = 3 then rb <= 1 - rb; end if;
        end if;
      end if;
    end if;
  end process;
end architecture;
