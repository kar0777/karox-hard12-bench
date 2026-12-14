import re
def green(c): return c['kind']=='test' and re.search(r'\d+ passed|^OK\b|\nOK\b',c['out']) and not re.search(r'[1-9]\d* (failed|errors?)\b|FAILED|\nERROR',c['out'])
