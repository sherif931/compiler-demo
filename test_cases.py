DEFAULT_CODE = """int main()
{
    int a;
    a=2;
    float b;
    b=50.2;
    if (a<10){
        print(a+b);
    }
}"""

TEST_CASES = {
    "Default (Valid: int, float, if, print)": DEFAULT_CODE,
    "Valid 2: if and else": """int main()
{
    int a;
    int b;
    float c;
    a = 10;
    b = 3;
    c = (a + b * 4) / 2.0 - (a - 1);
    if (a < b) {
        print(a);
    } else {
        print(c);
    }
    return 0;
}""",
    "Valid 3: Constant Folding & Propagation (3AC/Opt)": """int main()
{
    int k;
    int m;
    float total;
    k = 2 + 3 * 4;
    m = (100 - 20) / 4;
    total = (5.0 * 2.0) + (8.0 / 4.0);
    if (10 < 20) {
        print(k + m);
        print(total);
    }
    return 0;
}""",
    "Syntax Error 1: Missing Semicolon": """int main()
{
    int a;
    a = 5
    print(a);
}""",
    "Syntax Error 2: No Brackets": """int main()
{
    int a;
    a = (2 + 3 * (4 - 1);
}""",
    "Syntax Error 3: Wrong if Condition": """int main()
{
    int a;
    a = 5;
    if (a) {
        print(a);
    }
}""",
    "Semantic Error 1: Undeclared Variable": """int main()
{
    int a;
    a = x + 5;
}""",
    "Semantic Error 2: Double Declaration": """int main()
{
    int count;
    float count;
}""",
    "Semantic Error 3: float Assigned to int": """int main()
{
    int x;
    x = 3.14;
}""",
    "Semantic Error 4: Complex Failure": """int main()
{
    int base;
    int offset;
    float scale;
    float result;
    int uninit_val;

    base = 12;
    offset = 4;
    scale = 1.5;
    result = 0.0;

    if (base + offset * 2 > 15) {
        if (scale != 0.0) {
            result = (base * scale + offset) / 2.0;
            print(result);
        } else {
            result = base + uninit_val;
            print(result);
        }
    } else {
        base = (base + offset) * scale;
        print(base);
    }

    return 0;
}""",
}