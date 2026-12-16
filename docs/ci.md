# Пайплайн проєкту: розбір дефектів виклику ЛР4

## Дефект 1. Пайплайн не запускався на подію pull request

**Що було не так.** У секції `on:` файла `.github/workflows/ci.yml` був описаний лише тригер `push` для гілки `main`, а подія `pull_request` була відсутня. Через це перевірки `lint`, `test` і `build` взагалі не стартували на відкритих pull request до злиття змін, а в налаштуваннях захисту гілки (Rulesets) контексти перевірок не з'являлися для додавання в required status checks.

**Як побачив.** Одразу після відкриття PR #18 (`feat/tests-and-ci` → `main`) зі стартовими файлами виклику у списку перевірок pull request запустилися лише workflow «Перевірка курсу» та «Мутанти курсу», тоді як жоден job із workflow `CI` не з'явився.

**Як полагодив.** Додав тригер `pull_request` на гілку `main` у блок `on:` в `.github/workflows/ci.yml`:

```yaml
on:
  push:
    branches: [main]
  pull_request:
    branches: [main]
```

## Дефект 2. Відсутній крок отримання коду в job `lint`

**Що було не так.** У job `lint` першим кроком одразу викликався `actions/setup-python@v7` із параметром `cache: pip`, а потім `make lint`, але перед ними не було кроку `actions/checkout@v7`. Кожен job у GitHub Actions виконується на окремій віртуальній машині з порожнім робочим каталогом, тому без клонування репозиторію ні `setup-python` (який шукає файли залежностей для кешування), ні `make` (який шукає `Makefile`) не мають файлів проєкту.

**Як побачив.** При запуску пайплайна job `lint` завершується помилкою ще до запуску самого лінтера (`No file in /home/runner/work/... matched to [**/requirements*.txt, **/pyproject.toml]` на етапі кешування або `make: *** No rule to make target 'lint'. Stop.`), тоді як у сусідніх job `test` і `build` першим кроком стоїть `actions/checkout@v7`.

**Як полагодив.** Додав крок `actions/checkout@v7` на початок `steps:` у job `lint`:

```yaml
  lint:
    runs-on: ubuntu-latest
    steps:
      - name: Забрати код
        uses: actions/checkout@v7
```

## Дефект 3. Замасковане падіння тестів через `continue-on-error: true`

**Що було не так.** У job `test` на кроці `Тести` (`run: make test`) був встановлений параметр `continue-on-error: true`. Через нього GitHub Actions ігнорує ненульовий код повернення `pytest` і позначає job `test` зеленою галочкою навіть тоді, коли тести падають. Якщо такий job стоїть у required status checks, поламаний код безперешкодно проходить у захищений `main`.

**Як побачив.** Під час ревізії кроків job `test` у `.github/workflows/ci.yml` помітив прапорець `continue-on-error: true` перед `run: make test` — за наявності зламаного тесту job `build` (де цього прапорця немає) стає червоним на кроці покриття, а job `test` помилково лишається зеленим.

**Як полагодив.** Прибрав рядок `continue-on-error: true` із кроку `Тести` в job `test`, залишивши пряме виконання `make test`, щоб будь-яке падіння тесту робило перевірку червоною:

```yaml
      - name: Тести
        run: make test
```
