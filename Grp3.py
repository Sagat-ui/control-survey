import math

# ─────────────────────────────────────────────
#  Helper utilities
# ─────────────────────────────────────────────

def dms_to_dd(d, m, s):
    """Convert Degrees Minutes Seconds to decimal degrees."""
    return d + m / 60 + s / 3600


def dd_to_dms(dd):
    """Convert decimal degrees to (d, m, s) tuple."""
    d = int(dd)
    rem = (dd - d) * 60
    m   = int(rem)
    s   = round((rem - m) * 60, 4)
    return d, m, s


def dms_str(dd):
    d, m, s = dd_to_dms(dd)
    return f"{d} {m} {int(round(s))}"


def bearing_from_coords(N1, E1, N2, E2):
    """Whole-circle bearing (decimal degrees) from point 1 to point 2."""
    dN = N2 - N1
    dE = E2 - E1
    return math.degrees(math.atan2(dE, dN)) % 360


def rec(distance, bearing_dd):
    """REC(Distance, Bearing) → (dN, dE)."""
    r = math.radians(bearing_dd)
    return distance * math.cos(r), distance * math.sin(r)


def prompt_dms(prompt_text):
    """Prompt for angle in 'd m s' format; return decimal degrees."""
    while True:
        parts = input(prompt_text).strip().split()
        if len(parts) == 3:
            try:
                return dms_to_dd(int(parts[0]), int(parts[1]), float(parts[2]))
            except ValueError:
                pass
        print("  [!] Enter three numbers, e.g.  23 14 58")


def sep(char="=", width=80):
    print(char * width)


def print_table(rows, col_w, headers):
    fmt = "".join(f"{{:<{w}}}" for w in col_w)
    sep()
    print(fmt.format(*headers))
    sep(char="-")
    for row in rows:
        print(fmt.format(*[str(v) for v in row]))
    sep()


# ─────────────────────────────────────────────
#  Main program
# ─────────────────────────────────────────────

def main():
    sep("=")
    print("       PROVISIONAL CO-ORDINATES OF A NEW STATION")
    sep("=")

    # ── 1. Session information ────────────────────────────────────────────────
    date     = input("  Date                : ").strip()
    username = input("  Name of user        : ").strip()
    print()

    # ── 2. Station names ──────────────────────────────────────────────────────
    sep(char="-")
    print("  KNOWN AND UNKNOWN STATIONS")
    sep(char="-")
    known1_name  = input("  Name of 1st known station : ").strip()
    known2_name  = input("  Name of 2nd known station : ").strip()
    unknown_name = input("  Name of unknown station   : ").strip()
    print()

    # ── 3. Observed angles ────────────────────────────────────────────────────
    sep(char="-")
    print("  OBSERVED ANGLES  (enter values as  d m s,  e.g.  23 14 58)")
    sep(char="-")
    angle1_name = input(f"  Name of angle at {known1_name} (to {unknown_name})  : ").strip()
    angle1_dd   = prompt_dms(f"  Value of {angle1_name} (d m s)                 : ")
    print()
    angle2_name = input(f"  Name of angle at {known2_name} (to {unknown_name})  : ").strip()
    angle2_dd   = prompt_dms(f"  Value of {angle2_name} (d m s)                 : ")
    print()

    # ── 4. Input method ───────────────────────────────────────────────────────
    sep(char="-")
    print("  INPUT METHOD")
    print("  How are the bearings to the unknown station obtained?")
    print("    1. Co-ordinates  (compute join, then derive bearings)")
    print("    2. Direct bearings  (use bearings as provided)")
    sep(char="-")
    while True:
        choice = input("  Enter 1 or 2 : ").strip()
        if choice in ("1", "2"):
            break
        print("  [!] Please enter 1 or 2.")
    print()

    # ── Option 1: Co-ordinates → join → bearings
    if choice == "1":
        sep(char="-")
        print("  CO-ORDINATES OF KNOWN STATIONS")
        sep(char="-")
        N1 = float(input(f"  Northing (N) of {known1_name} : "))
        E1 = float(input(f"  Easting  (E) of {known1_name} : "))
        N2 = float(input(f"  Northing (N) of {known2_name} : "))
        E2 = float(input(f"  Easting  (E) of {known2_name} : "))
        print()

        # Join computation
        dN_join   = N2 - N1
        dE_join   = E2 - E1
        dist_join = math.sqrt(dN_join ** 2 + dE_join ** 2)
        join_12   = math.degrees(math.atan2(dE_join, dN_join)) % 360
        join_21   = (join_12 + 180) % 360

        # Bearings from join
        temp1 = join_12 - angle1_dd
        if temp1 < 0:
            temp1 = temp1 + 360
        bearing1_dd = temp1

        bearing2_dd = (join_21 + angle2_dd) % 360

    # ── Option 2: Direct bearings (use as provided)
    else:
        sep(char="-")
        print("  DIRECT BEARINGS FROM KNOWN STATIONS TO UNKNOWN")
        sep(char="-")
        bearing1_dd = prompt_dms(f"  Bearing from {known1_name} to {unknown_name} (d m s) : ")
        bearing2_dd = prompt_dms(f"  Bearing from {known2_name} to {unknown_name} (d m s) : ")
        print()

        # Co-ordinates still needed for final coordinates
        sep(char="-")
        print("  CO-ORDINATES OF KNOWN STATIONS")
        sep(char="-")
        N1 = float(input(f"  Northing (N) of {known1_name} : "))
        E1 = float(input(f"  Easting  (E) of {known1_name} : "))
        N2 = float(input(f"  Northing (N) of {known2_name} : "))
        E2 = float(input(f"  Easting  (E) of {known2_name} : "))
        print()

        # Join not computed - set placeholders
        dN_join   = None
        dE_join   = None
        dist_join = None
        join_12   = None
        join_21   = None

    # Identify larger / smaller bearing station
    if bearing1_dd >= bearing2_dd:
        larger_name = known1_name
        smaller_name = known2_name
        bearing_lg = bearing1_dd
        bearing_sm = bearing2_dd
    else:
        larger_name = known2_name
        smaller_name = known1_name
        bearing_lg = bearing2_dd
        bearing_sm = bearing1_dd

    # Assign N, E to larger and smaller bearing stations
    if larger_name == known1_name:
        N_lg, E_lg = N1, E1
        N_sm, E_sm = N2, E2
    else:
        N_lg, E_lg = N2, E2
        N_sm, E_sm = N1, E1

    # ── Step i: Changes in N, E and bearing ──────────────────────────────────
    dN_st  = N_sm - N_lg
    dE_st  = E_sm - E_lg
    d_beta = bearing_lg - bearing_sm

    # ── Step ii: Distances from known stations to unknown ─────────────────────
    sin_db = math.sin(math.radians(d_beta))
    rad_lg = math.radians(bearing_lg)
    rad_sm = math.radians(bearing_sm)

    d_lg_unk = abs(
        (dN_st * math.sin(rad_sm)) - (dE_st * math.cos(rad_sm))
    ) / sin_db

    d_sm_unk = abs(
        (dN_st * math.sin(rad_lg)) - (dE_st * math.cos(rad_lg))
    ) / sin_db

    # ── Step iii: REC(Distance, Bearing) → (dN, dE) ──────────────────────────
    dN_from_lg, dE_from_lg = rec(d_lg_unk, bearing_lg)
    dN_from_sm, dE_from_sm = rec(d_sm_unk, bearing_sm)

    # ── Step iv: Provisional co-ordinates of unknown station ──────────────────
    N_unk_lg = N_lg + dN_from_lg
    E_unk_lg = E_lg + dE_from_lg

    N_unk_sm = N_sm + dN_from_sm
    E_unk_sm = E_sm + dE_from_sm

    N_avg = (N_unk_lg + N_unk_sm) / 2
    E_avg = (E_unk_lg + E_unk_sm) / 2

    # =========================================================================
    #  RESULTS OUTPUT
    # =========================================================================
    print()
    sep("=")
    print("           COMPUTATION OF PROVISIONAL CO-ORDINATES")
    sep("=")
    print(f"  Date : {date:<30}  Computed by : {username}")
    sep()

    # Join (only if computed)
    if choice == "1":
        print(f"\n  JOIN  :  {known1_name}  <-->  {known2_name}")
        sep(char="-")
        print(f"  (POL function applied to dN and dE to get Distance and Bearing)")
        sep(char="-")
        print(f"    dN  =  N({known2_name}) - N({known1_name})  =  {N2:.4f} - {N1:.4f}  =  {dN_join:>12.4f}  m")
        print(f"    dE  =  E({known2_name}) - E({known1_name})  =  {E2:.4f} - {E1:.4f}  =  {dE_join:>12.4f}  m")
        print(f"    POL(dN, dE)  -->  Distance  =  {dist_join:.4f} m")
        print(f"                      Bearing {known1_name} -> {known2_name}  =  {dms_str(join_12)}")
        print(f"                      Bearing {known2_name} -> {known1_name}  =  {dms_str(join_21)}")
        sep(char="-")

    # Bearings to unknown
    print(f"\n  BEARINGS TO UNKNOWN STATION  ({unknown_name})")
    sep(char="-")
    if choice == "1":
        # Show calculation
        print(f"  Bearing {known1_name} -> {unknown_name}:")
        print(f"    Join bearing ({known1_name} -> {known2_name}) =  {dms_str(join_12)}")
        temp1_val = join_12 - angle1_dd
        print(f"    - Observed angle {angle1_name}           = -{dms_str(angle1_dd)}")
        print(f"    Raw result                         =  {temp1_val:.4f}")
        if temp1_val < 0:
            bearing1_dd = temp1_val + 360
            print(f"    + 360 (negative result)                 =  {bearing1_dd:.4f}")
        else:
            bearing1_dd = temp1_val
        print(f"    Bearing {known1_name} -> {unknown_name}           =  {dms_str(bearing1_dd)}")
        print()
        print(f"  Bearing {known2_name} -> {unknown_name}:")
        print(f"    Back bearing ({known2_name} -> {known1_name}) =  {dms_str(join_21)}")
        print(f"    + Observed angle {angle2_name}           = +{dms_str(angle2_dd)}")
        print(f"    Bearing {known2_name} -> {unknown_name}           =  {dms_str(bearing2_dd)}")
    else:
        # Direct bearings - just show them
        print(f"  Bearing {known1_name} -> {unknown_name}           =  {dms_str(bearing1_dd)}  (as provided)")
        print(f"  Bearing {known2_name} -> {unknown_name}           =  {dms_str(bearing2_dd)}  (as provided)")
    sep(char="-")
    if choice == "1":
        print(f"    Larger  bearing station  :  {larger_name}  ({dms_str(bearing_lg)})")
        print(f"    Smaller bearing station  :  {smaller_name}  ({dms_str(bearing_sm)})")
    else:
        print(f"    Larger  bearing station  :  {larger_name}")
        print(f"    Smaller bearing station  :  {smaller_name}")

    # Changes
    print(f"\n  Changes")
    print(f"  {'Change in Northing (dN)':<40} : {dN_st:>14.4f}  m")
    print(f"  {'Change in Easting  (dE)':<40} : {dE_st:>14.4f}  m")
    print(f"  {'Change in Bearing  (dBeta)':<40} : {dms_str(d_beta):>25}")

    # Distances
    sep(char="-")
    print(f"  Distances from known stations to {unknown_name}")
    sep(char="-")
    print(f"  {'d(' + larger_name  + '  ->  ' + unknown_name + ')':<40} : {d_lg_unk:>14.4f}  m")
    print(f"  {'d(' + smaller_name + '  ->  ' + unknown_name + ')':<40} : {d_sm_unk:>14.4f}  m")
    sep(char="-")

    # REC results
    print(f"\n  REC(Distance, Bearing)  ->  dN, dE")
    print(f"  From {larger_name:<12}  dN = {dN_from_lg:>14.4f} m     dE = {dE_from_lg:>14.4f} m")
    print(f"  From {smaller_name:<12}  dN = {dN_from_sm:>14.4f} m     dE = {dE_from_sm:>14.4f} m")

    # Main table
    print(f"\n  Provisional co-ordinates table")
    print()

    col_w   = [22, 16, 16, 14, 14, 18]
    headers = ["Station", "Northings", "Eastings", "Distance (m)", "Bearing", ""]

    rows = [
        [unknown_name,          f"{N_unk_lg:.4f}",  f"{E_unk_lg:.4f}",  "-",              "-",           "<-- from " + larger_name],
        ["Change in coordinates", f"{dN_from_lg:.4f}", f"{dE_from_lg:.4f}", f"{d_lg_unk:.4f}", "-",           ""],
        [larger_name,            f"{N_lg:.4f}",     f"{E_lg:.4f}",      "-",              dms_str(bearing_lg),  "(larger bearing)"],
        ["Change in coordinates", f"{dN_st:.4f}",   f"{dE_st:.4f}",     "-",              dms_str(d_beta),     ""],
        [smaller_name,           f"{N_sm:.4f}",     f"{E_sm:.4f}",      "-",              dms_str(bearing_sm), "(smaller bearing)"],
        ["Change in coordinates", f"{dN_from_sm:.4f}", f"{dE_from_sm:.4f}", f"{d_sm_unk:.4f}", "-",           ""],
        [unknown_name,           f"{N_unk_sm:.4f}", f"{E_unk_sm:.4f}",  "-",              "-",           "<-- from " + smaller_name],
    ]
    print_table(rows, col_w, headers)

    tol    = 0.001
    dN_err = abs(N_unk_lg - N_unk_sm)
    dE_err = abs(E_unk_lg - E_unk_sm)
    if dN_err <= tol and dE_err <= tol:
        print(f"  [OK] Results AGREE to within {tol} m.  No discrepancy detected.")
    else:
        print(f"  [WARNING] Discrepancy in N : {dN_err:.4f} m")
        print(f"  [WARNING] Discrepancy in E : {dE_err:.4f} m")

    sep("=")
    print(f"  PROVISIONAL CO-ORDINATES  OF  {unknown_name.upper()}")
    print(f"      Northing (N) = {N_avg:.4f} m")
    print(f"      Easting  (E) = {E_avg:.4f} m")
    sep("=")


# ─────────────────────────────────────────────
if __name__ == "__main__":
    main()
    input("\nPress enter to exit.")
