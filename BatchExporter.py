import os
from datetime import datetime
import maya.OpenMayaUI as omui
import importlib.util
import sys
import maya.cmds as cmds
import shiboken2
import glob
from PySide2 import QtWidgets, QtUiTools, QtCore

module_path = "C:\\Users\\franc\\Documents\\PythonProjects\\BatchExporter"

def loadModuleFromPath(filePath: str):
    spec = importlib.util.spec_from_file_location("module.name", filePath)
    module = importlib.util.module_from_spec(spec)
    sys.modules["module.name"] = module
    spec.loader.exec_module(module)
    return module

def run():
    global win
    try:
        win.close()
    except:
        pass
    win = BatchExporterUi()
    win.show()

class BatchExporterUi(QtWidgets.QDialog):
    def __init__(self):
        super(BatchExporterUi, self).__init__(self.get_maya_main_window())
        file_path = r"C:\\Users\\franc\\Documents\\PythonProjects\\BatchExporter\\BatchExporter.ui"

        loader = QtUiTools.QUiLoader()
        file = QtCore.QFile(file_path)
        file.open(QtCore.QFile.ReadOnly)
        self.ui = loader.load(file, parentWidget=self)
        file.close()
        self.connect_ui_elements()

        # Set window properties
        self.setWindowTitle("BatchExporter")
        self.setWindowFlags(self.windowFlags() | QtCore.Qt.WindowStaysOnTopHint)

    @staticmethod
    def get_maya_main_window():
        main_window_ptr = omui.MQtUtil.mainWindow()
        return shiboken2.wrapInstance(int(main_window_ptr), QtWidgets.QWidget)

    def browse_path(self, line_edit):
        file_path = cmds.fileDialog2(fileMode=2, caption="Select a File to Open")
        files = glob.glob(os.path.join(file_path[0], "**", "*.ma"), recursive=True)
        ma_files=[]
        line_edit.setText(file_path[0])
        if line_edit.objectName()=="lineEdit_maya_files_path":
            for file in files:
                if file.endswith(".ma"):
                    ma_files.append(file)

        self.ui.table_widget_maya_files.clear()
        self.ui.table_widget_maya_files.setRowCount(len(ma_files))
        self.ui.table_widget_maya_files.setColumnCount(2)
        self.ui.table_widget_maya_files.setHorizontalHeaderLabels(["File Name", "Last Modified"])

        for idx, file in enumerate(ma_files):
            item = QtWidgets.QTableWidgetItem(file.replace(file_path[0]+"\\", ""))
            self.ui.table_widget_maya_files.setItem(idx, 0, item)

            file = os.path.join(file_path[0], file)
            # last modified date
            if os.path.exists(file):
                timestamp = os.path.getmtime(file)
                dt_string = datetime.fromtimestamp(timestamp).strftime("%Y-%m-%d %H:%M")
            else:
                dt_string = "Not found"

            date_item = QtWidgets.QTableWidgetItem(dt_string)
            self.ui.table_widget_maya_files.setItem(idx, 1, date_item)

    def add_scripts_to_combobox(self):
        folder = r"C:\\Users\\franc\\Documents\\PythonProjects\\BatchExporter\\scripts"
        self.ui.lineEdit_python_files_path.setText(folder)
        #py_files = []

        for file in os.listdir(folder):
            if file.endswith(".py"):
                self.ui.comboBox_python_scripts.addItem(file)

        # Path where your scripts live
        SCRIPTS_PATH = folder

        # Ensure Maya can find them
        if SCRIPTS_PATH not in sys.path:
            sys.path.append(SCRIPTS_PATH)

    def export(self):
        self.progress_window = loadModuleFromPath(f"{module_path}\\ProgressWindowUi.py").ProgressWindowUi(self)
        self.progress_window.show()

        files = self.ui.table_widget_maya_files.selectedItems()

        for x, file in enumerate(files):

            #TODO: add batch process

            self.progress_window.add_text(x, file.text())
            file_amount = len(files)
            percent = 100/file_amount
            self.progress_window.set_progress((x+1)*percent)
            cmds.file(file.text(), open=True, force=True)
            script = self.ui.comboBox_python_scripts.currentText()
            script = script.replace(".py","")
            print(script)
            module = importlib.import_module(script)
            importlib.reload(module)  # reload so updates take effect
            module.do_whatever()  # your script should define a run() function

            cmds.file(save=True)


    def connect_ui_elements(self):
        """for project in self.projects:
            self.ui.comboBox_python_scripts.addItem()"""
        self.add_scripts_to_combobox()
        self.ui.button_execute.clicked.connect(self.export)
        self.ui.button_browse_maya_files.clicked.connect(lambda: self.browse_path(self.ui.lineEdit_maya_files_path))
        self.ui.button_browse_python_files.clicked.connect(lambda: self.browse_path(self.ui.lineEdit_python_files_path))


run()