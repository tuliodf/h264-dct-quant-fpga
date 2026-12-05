library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity dct4x4 is
  generic (W_IN : positive := 9);
  port (
    clk, rst       : in  std_logic;
    in_valid       : in  std_logic;
    in_ready       : out std_logic;
    x0, x1, x2, x3 : in  signed(W_IN - 1 downto 0);
    out_valid      : out std_logic;
    out_col        : out unsigned(1 downto 0);
    y0, y1, y2, y3 : out signed(W_IN + 5 downto 0)
  );
end entity;

architecture rtl of dct4x4 is
  constant WM : positive := W_IN + 3;
  constant WO : positive := W_IN + 6;

  type row_t  is array (0 to 3) of signed(WM - 1 downto 0);
  type bank_t is array (0 to 3) of row_t;

  type estado_t is (ENCHENDO, ESVAZIANDO);
  signal estado     : estado_t := ENCHENDO;
  signal bank       : bank_t;
  signal wrow, rcol : unsigned(1 downto 0) := "00";

  signal r0, r1, r2, r3 : signed(WM - 1 downto 0);
  signal c0, c1, c2, c3 : signed(WM - 1 downto 0);
  signal k0, k1, k2, k3 : signed(WO - 1 downto 0);
begin
  in_ready <= '1' when estado = ENCHENDO else '0';

  u_row : entity work.dct4_1d
    generic map (W_IN => W_IN)
    port map (x0, x1, x2, x3, r0, r1, r2, r3);

  c0 <= bank(0)(to_integer(rcol));
  c1 <= bank(1)(to_integer(rcol));
  c2 <= bank(2)(to_integer(rcol));
  c3 <= bank(3)(to_integer(rcol));

  u_col : entity work.dct4_1d
    generic map (W_IN => WM)
    port map (c0, c1, c2, c3, k0, k1, k2, k3);

  process (clk)
  begin
    if rising_edge(clk) then
      if rst = '1' then
        estado <= ENCHENDO;
        wrow <= "00"; rcol <= "00";
        out_valid <= '0';
      else
        out_valid <= '0';
        case estado is
          when ENCHENDO =>
            if in_valid = '1' then
              bank(to_integer(wrow)) <= (r0, r1, r2, r3);
              wrow <= wrow + 1;
              if wrow = 3 then
                estado <= ESVAZIANDO;
              end if;
            end if;

          when ESVAZIANDO =>
            y0 <= k0; y1 <= k1; y2 <= k2; y3 <= k3;
            out_col   <= rcol;
            out_valid <= '1';
            rcol <= rcol + 1;
            if rcol = 3 then
              estado <= ENCHENDO;
            end if;
        end case;
      end if;
    end if;
  end process;
end architecture;
