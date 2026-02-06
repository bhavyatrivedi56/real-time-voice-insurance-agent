def safe_convert(inputs):
    ouput = []
    for value in inputs:
        if value:
            if isinstance(value,(int,float)):
                ouput.append(value)
            if isinstance(value,str):    
                s = value.strip()

                if not s:
                    continue
                try:
                    ouput.append(int(s))

                except ValueError:
                    try:
                        ouput.append(float(s))

                    except ValueError:
                        continue
            
    return ouput