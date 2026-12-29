def quantite_recommandee(demande_prevue, stock_securite, stock_actuel) -> int:
    """
    RG7 : quantite_recommandee = max(0, demande_prevue + stock_securite - stock_actuel)
    """
    valeur = float(demande_prevue) + float(stock_securite) - float(stock_actuel)
    return max(0, int(round(valeur)))
