from typing import Callable
import plotly.graph_objects as go
import itertools


Callback = Callable[[...], go.Figure | list[go.Figure]]


class Report:

    def __init__(
        self,
        callback: Callback,
        **filters: dict[str, list],
    ):
        self.callback = callback
        self.filters = filters

    def to_html(self):
        filters_html = ""
        for arg, values in self.filters.items():
            options_html = ""
            for value in values:
                options_html += f"<option value='{hash(value)}'>{value}</option>"

            filters_html += f"""
            <label>{arg}</label>
            <select id='{arg}' name='{arg}'>
                {options_html}
            </select>
            """

        figs_html = ""
        first = True
        for combination in itertools.product(*list(self.filters.values())):
            kwargs = dict(zip(self.filters.keys(), combination))
            figs = self.callback(**kwargs)
            if not isinstance(figs, (list, tuple)):
                figs = [figs]

            for fig in figs:
                # Make figure responsive by setting autosize
                inner_fig_html = fig.to_html(
                    full_html=False,
                    config=dict(responsive=True, scrollZoom=False, doubleClick=False),
                    include_plotlyjs="cdn"
                )

                if first:
                    display = "block"
                else:
                    display = "none"

                combination_hashes = [str(hash(value)) for value in combination]
    
                figs_html += f"""
                <div class="figure" id="{'-'.join(combination_hashes)}" style="display:{display};">
                    {inner_fig_html}
                </div>
                """

            first = False

        html = f"""
        <!DOCTYPE html>
        <html lang="en">

        <head>
            <meta charset="UTF-8">
            <link href='https://fonts.googleapis.com/css?family=Open%20Sans' rel='stylesheet'>
            <style>

                body {{
                    display: flex;
                    flex-direction: column;
                    height: 100vh;
                    align-items: center;
                    font-family: 'Open Sans';
                    margin: 0;
                    padding: 20px;
                    box-sizing: border-box;
                }}

                #main {{
                    width: 100%;
                    max-width: 2000px;
                }}

                .filters {{
                    display: grid;
                    grid-template-columns: repeat(2, auto);
                    gap: 10px;
                    margin-bottom: 20px;
                    place-self: start;
                }}

                .content {{
                    width: 100%;
                }}

                .figure {{
                    display: block;
                    width: 100%;
                }}

            </style>
        </head>

        <body>
            <div id="main">
                <div class="filters">
                    {filters_html}
                </div>
                <div class="content">
                    {figs_html}
                </div>
            </div>

            <script>
                const filters = document.querySelectorAll('select');
                filters.forEach(filter => {{
                    filter.addEventListener('change', () => {{
                        const selectedValues = Array.from(filters).map(f => f.value);
                        const targetID = selectedValues.join('-');
                        document.querySelectorAll('.figure').forEach(fig => {{
                            fig.style.display = fig.id === targetID ? 'block' : 'none';
                        }});
                        // Trigger resize to make Plotly recalculate width
                        window.dispatchEvent(new Event('resize'));
                    }});
                }});
            </script>
        </body>
        """

        return html

    def _repr_html_(self):
        return self.to_html()

    def write_html(self, path):
        with open(path, "w", encoding='utf-8') as output_file:
            output_file.write(self.to_html())
