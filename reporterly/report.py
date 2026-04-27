from typing import Any

import plotly.graph_objects as go


class Report:
    def __init__(
        self,
    ):
        self.mapping: list[tuple[dict[str, Any], go.Figure | list[go.Figure]]] = []

    def add(self, selection: dict[str, Any], figure: go.Figure | list[go.Figure]):
        self.mapping.append((selection, figure))

    def _get_filters(self):
        filters = {}
        for item, _ in self.mapping:
            for arg, value in item.items():
                if arg not in filters:
                    filters[arg] = set()
                filters[arg].add(value)

        return filters

    def _make_filters_html(self):
        filters_html = ""
        for label, options in self._get_filters().items():
            options_html = ""
            for option in options:
                options_html += f"<option value='{hash(option)}'>{option}</option>"

            filters_html += f"""
            <label>{label}</label>
            <select id='{label}' name='{label}'>
                {options_html}
            </select>
            """

        return filters_html

    def _make_figures_html(self):
        figs_html = ""
        for selection, figs in self.mapping:
            if not isinstance(figs, (list, tuple)):
                figs = [figs]

            for fig in figs:
                # Make figure responsive by setting autosize
                inner_fig_html = fig.to_html(
                    full_html=False,
                    config=dict(responsive=True, scrollZoom=False, doubleClick=False),
                    include_plotlyjs="cdn",
                )

                selection_hashes = [str(hash(value)) for value in selection.values()]

                figs_html += f"""
                <div class="figure" id="{'-'.join(selection_hashes)}" style="display:none;">
                    {inner_fig_html}
                </div>
                """

        return figs_html

    def to_html(self):
        filters_html = self._make_filters_html()
        figs_html = self._make_figures_html()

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
                    display: flex;
                    flex-direction: column;
                    width: 100%;
                    max-width: 2000px;
                    height: 100%;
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
                    height: 100%;
                    min-height: 0;
                    display: flex;
                    flex-direction: column;
                    flex-grow: 1;
                }}

                .figure {{
                    display: block;
                    width: 100%;
                    height: 100%;
                }}

                /* Force Plotly's inner divs to fill height */
                .figure > div {{
                    height: 100% !important;
                }}

                .figure .plotly-graph-div {{
                    height: 100% !important;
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
                // Run on page load
                window.addEventListener('load', () => {{
                    const event = new Event('change');
                    filters.forEach(filter => filter.dispatchEvent(event));
                }});
            </script>
        </body>
        """

        return html

    def _repr_html_(self):
        return self.to_html()

    def write_html(self, path):
        with open(path, "w", encoding="utf-8") as output_file:
            output_file.write(self.to_html())
