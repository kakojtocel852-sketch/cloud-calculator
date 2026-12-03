"""Учебный веб-калькулятор для размещения в облаке."""
from decimal import Decimal, InvalidOperation

from flask import Flask, render_template, request

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 4096


def calculate(first, second, operation):
    """Проверяем числа и выполняем только одну из четырёх операций."""
    try:
        if not first or not second or max(len(first), len(second)) > 40:
            raise ValueError("Введите два числа длиной не более 40 символов.")
        a = Decimal(first.replace(",", "."))
        b = Decimal(second.replace(",", "."))
    except InvalidOperation:
        raise ValueError("Введите корректные числа.") from None
    for number in (a, b):
        if not number.is_finite():
            raise ValueError("Введите конечные числа.")
        if number.copy_abs() > Decimal("1e9") or (number != 0 and number.copy_abs() < Decimal("1e-9")):
            raise ValueError("Модуль числа должен быть от 0,000000001 до 1 000 000 000; ноль разрешён.")
    if operation == "+":
        result = a + b
    elif operation == "-":
        result = a - b
    elif operation == "*":
        result = a * b
    elif operation == "/":
        if b == 0:
            raise ValueError("На ноль делить нельзя.")
        result = a / b
    else:
        raise ValueError("Выберите операцию из списка.")
    text = format(result, "f")
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return "0" if result == 0 else text


@app.route("/", methods=["GET", "POST"])
def index():
    first, second, operation = "", "", "+"
    result = error = None
    if request.method == "POST":
        first = request.form.get("first", "").strip()
        second = request.form.get("second", "").strip()
        operation = request.form.get("operation", "+")
        try:
            result = calculate(first, second, operation)
        except ValueError as exc:
            error = str(exc)
    return render_template("index.html", first=first, second=second,
                           operation=operation, result=result, error=error)


@app.after_request
def security_headers(response):
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; script-src 'none'; frame-ancestors 'none'; "
        "base-uri 'none'; form-action 'self'"
    )
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Cache-Control"] = "no-store"
    return response


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
