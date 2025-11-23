from fit_tool.fit_file_builder import FitFileBuilder

builder = FitFileBuilder(auto_define=True)
fit_file = builder.build()
print(dir(fit_file))
