import maya.cmds as cmds
from PySide2 import QtWidgets, QtUiTools, QtCore


class ProgressWindowUi(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super(ProgressWindowUi, self).__init__(parent)
        file_path = r"C:\Users\franc\Documents\PythonProjects\BatchExporter\ProgressWindow.ui"

            # Load the popup UI
        loader = QtUiTools.QUiLoader()
        file = QtCore.QFile(file_path)
        file.open(QtCore.QFile.ReadOnly)
        self.ui = loader.load(file, parentWidget=self)
        file.close()

        # Set window properties
        self.setWindowTitle("Popup Window")
        self.setWindowFlags(self.windowFlags() | QtCore.Qt.WindowStaysOnTopHint)
        self.parentUi = parent

        self.ui.button_close.clicked.connect(self.cancel)

    def set_progress(self, value: int):
        self.ui.progress_bar.setValue(value)
        QtWidgets.QApplication.processEvents()

    def add_text(self,x ,file):
        self.ui.table_widget_batched_files.setRowCount(x+1)
        item = QtWidgets.QTableWidgetItem(file)
        self.ui.table_widget_batched_files.setItem(x, 0, item)
    def cancel(self):
        self.close()
