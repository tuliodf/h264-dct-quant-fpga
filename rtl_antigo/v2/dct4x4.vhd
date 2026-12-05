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

  type estado_t is (CARREGA, LINHAS, COLUNAS);
  signal estado : estado_t := CARREGA;
  signal bank   : bank_t;
  signal cnt    : unsigned(1 downto 0) := "00";

  signal b0, b1, b2, b3 : signed(WM - 1 downto 0);
  signal k0, k1, k2, k3 : signed(WO - 1 downto 0);
begin
  in_ready <= '1' when estado = CARREGA else '0';

  b0 <= bank(to_integer(cnt))(0) when estado = LINHAS else bank(0)(to_integer(cnt));
  b1 <= bank(to_integer(cnt))(1) when estado = LINHAS else bank(1)(to_integer(cnt));
  b2 <= bank(to_integer(cnt))(2) when estado = LINHAS else bank(2)(to_integer(cnt));
  b3 <= bank(to_integer(cnt))(3) when estado = LINHAS else bank(3)(to_integer(cnt));

  u_bf : entity work.dct4_1d
    generic map (W_IN => WM)
    port map (b0, b1, b2, b3, k0, k1, k2, k3);

  process (clk)
  begin
    if rising_edge(clk) then
      if rst = '1' then
        estado <= CARREGA;
        cnt <= "00";
        out_valid <= '0';
      else
        out_valid <= '0';
        case estado is
          when CARREGA =>
            if in_valid = '1' then
              bank(to_integer(cnt)) <= (resize(x0, WM), resize(x1, WM),
                                        resize(x2, WM), resize(x3, WM));
              cnt <= cnt + 1;
              if cnt = 3 then estado <= LINHAS; end if;
            end if;

          when LINHAS =>
            bank(to_integer(cnt)) <= (resize(k0, WM), resize(k1, WM),
                                      resize(k2, WM), resize(k3, WM));
            cnt <= cnt + 1;
            if cnt = 3 then estado <= COLUNAS; end if;

          when COLUNAS =>
            y0 <= k0; y1 <= k1; y2 <= k2; y3 <= k3;
            out_col   <= cnt;
            out_valid <= '1';
            cnt <= cnt + 1;
            if cnt = 3 then estado <= CARREGA; end if;
        end case;
      end if;
    end if;
  end process;
end architecture;
