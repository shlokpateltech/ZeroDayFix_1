"""
Timetable Data & Smart Search — CampusIQ (ABV-IIITM Gwalior)
Source: Tentative Lecture Schedule - Even Semester (2026-27) (w.e.f. Jan 01, 2027)
21 batches, 419 slots, 85 faculty codes, full subject abbreviation list.
"""

import difflib
import re

SUBJECTS = {
    "AICD": "Analog IC Design",
    "ACEE": "Advanced Concepts in Electronics Engineering",
    "ACNS": "Advanced Computer Networks and Security",
    "AES": "Advanced Embedded Systems",
    "AES LAB": "Advanced Embedded Systems Lab",
    "ANLP": "Advanced Natural Language Processing",
    "ANM": "Advanced Numerical Methods",
    "ANM LAB": "Advanced Numerical Methods Lab",
    "ASPM": "Advertising and Sales Promotion Management",
    "AET": "Approximation and Estimation theory",
    "AE": "Analog Electronics",
    "AE LAB": "Analog Electronics Lab",
    "AIP": "Applied Image Processing",
    "AER": "Art of Engineering Research",
    "AI": "Artificial Intelligence",
    "AIML": "Artificial Intelligence and Machine Learning",
    "AIML LAB": "Artificial Intelligence and Machine Learning Lab",
    "AI LAB": "Artificial Intelligence Lab",
    "AS": "Autonomous Systems",
    "BSP": "Biomedical Signal Processing",
    "BT": "Blockchain Technology",
    "CCS": "Cloud Computing and Services",
    "CCS Lab": "Cloud Computing and Services Lab",
    "CCT": "Cloud Computing Technology",
    "CAD VLSI": "CAD for VLSI",
    "DVT": "Design Verification and Testing",
    "DTR": "Drone Technology and Robotics",
    "BDA": "Big Data Analytics",
    "BDA LAB BATCH I": "Big data & Data Analytics Lab Batch I",
    "BDA LAB BATCH II": "Big data & Data Analytics Lab Batch II",
    "BRM": "Business Research Method",
    "CXN": "Complex Networks",
    "CLA": "Computational Linear Algebra",
    "CLA TR": "Computational Linear Algebra TR",
    "CN": "Computer Networks",
    "CN LAB": "Computer Networks Lab",
    "CN LAB BATCH I": "Computer Networks Lab Batch I",
    "CN LAB BATCH II": "Computer Networks Lab Batch II",
    "CN LAB C1": "Computer Networks Lab C1",
    "CN LAB C2": "Computer Networks Lab C2",
    "CN LAB C3": "Computer Networks Lab C3",
    "CS": "Control System",
    "CS TR": "Control System TR",
    "COT": "Convex Optimization techniques",
    "VLSI SP": "VLSI Signal Processing",
    "VLSISP": "VLSI Signal Processing",
    "IF": "Internal Finance",
    "CM": "Change Management",
    "CNS": "Cryptography and Network Security",
    "CFTT": "Cyber Forensics: Tools and Techniques",
    "CFTT LAB": "Cyber Forensics: Tools and Techniques Lab",
    "CPS": "Cyber Physical Systems",
    "DMDW": "Data Mining and Data Warehousing",
    "DS": "Data Structures",
    "DIS": "Distributed System",
    "DS LAB BATCH I": "Data Structures Lab Batch I",
    "DS LAB BATCH II": "Data Structures Lab Batch II",
    "DM": "Decision Modeling",
    "DM LAB BATCH I": "Decision Modeling Lab Batch I",
    "DM LAB BATCH II": "Decision Modeling Lab Batch II",
    "DMO": "Decision Modelling and Optimization",
    "DSES": "Decision Support and Expert System",
    "DL": "Deep Learning",
    "DL LAB": "Deep Learning Lab",
    "DLAS": "Deep Learning for Autonomous Systems",
    "DLT": "Deep Learning Techniques",
    "DC": "Digital Communication",
    "DE": "Digital Electronics",
    "DE LAB BATCH I": "Digital Electronics Lab Batch I",
    "DE LAB BATCH II": "Digital Electronics Lab Batch II",
    "EES": "Ecology and Environment Sciences",
    "E GOV": "E-Governance",
    "ERM": "Engineering Research Methodology",
    "ERM TR": "Engineering Research Methodology TR",
    "E&I": "Entrepreneurship and Innovation",
    "FEM": "Financial Engineering and Management",
    "FM": "Financial Management",
    "FVSP": "Formal Verification and Security Protocol",
    "FSA": "Fuzzy Sets and Applications",
    "GAT": "Game Theory",
    "GAI": "Generative Artificial Intelligence",
    "GT": "Graph Theory",
    "GT LAB C1": "Graph Theory Lab C1",
    "GT LAB C2": "Graph Theory Lab C2",
    "GT LAB C3": "Graph Theory Lab C3",
    "G&N": "Graphs and Networks",
    "HWS": "Hardware Workshop",
    "HWS LAB BATCH I": "Hardware Workshop Lab Batch I",
    "HWS LAB BATCH II": "Hardware Workshop Lab Batch II",
    "HCI": "Human Computer Interaction",
    "HRM": "Human Resource Management",
    "IIOTC": "Industrial IoT Communication",
    "IPS": "Information Privacy and Security",
    "IRE": "Information Retrieval and Extraction",
    "SAS": "Sensor for Autonomous System",
    "SAPM": "Security Analysis and Portfolio Management",
    "MR": "Marketing Research",
    "ISS": "Information Security Systems",
    "ISS LAB BATCH I": "Information Security Systems Lab Batch I",
    "ISS LAB BATCH II": "Information Security Systems Lab Batch II",
    "IOTA": "IoT and Applications",
    "IOTA LAB": "IoT and Applications Lab",
    "IOTS": "IoT and its security",
    "LTM": "Leadership and Talent Management",
    "ML": "Machine Learning",
    "ML LAB BATCH I": "Machine Learning Lab Batch I",
    "ML LAB BATCH II": "Machine Learning Lab Batch II",
    "ML LAB G1": "Machine Learning Lab G1",
    "ML LAB G2": "Machine Learning Lab G2",
    "ML LAB G3": "Machine Learning Lab G3",
    "MM": "Marketing Management",
    "MFC": "Mathematical Foundations of Computing",
    "MFC TR": "Mathematical Foundations of Computing TR",
    "MFC TR BATCH I": "Mathematical Foundations of Computing TR Batch I",
    "MFC TR BATCH II": "Mathematical Foundations of Computing TR Batch II",
    "MDC": "Memory Devices and Circuit",
    "MES": "Microcontroller and Embedded Systems",
    "MES LAB": "Microcontroller and Embedded Systems Lab",
    "M&I": "Microprocessor and Interfacing",
    "M&I LAB": "Microprocessor and Interfacing Lab",
    "MAT": "Mobile Application Technologies",
    "MAT LAB BATCH I": "Mobile Application Technologies Lab Batch I",
    "MAT LAB BATCH II": "Mobile Application Technologies Lab Batch II",
    "MAT TR BATCH I": "Mobile Application Technologies TR Batch I",
    "MAT TR BATCH II": "Mobile Application Technologies TR Batch II",
    "M COM": "Mobile Computing",
    "MCOM": "Mobile Computing",
    "M&S": "Modelling and Simulation",
    "MDA": "Multivariate Data Analysis",
    "MDA LAB": "Multivariate Data Analysis Lab",
    "NLP": "Natural Language Processing",
    "NLP LAB BATCH I": "Natural Language Processing Lab Batch I",
    "NLP LAB BATCH II": "Natural Language Processing Lab Batch II",
    "NIC": "Nature Inspired Computing",
    "NGN": "Next Generation Networks",
    "OOPS": "Object Oriented Programming",
    "OOPS LAB BATCH I": "Object Oriented Programming Lab Batch I",
    "OOPS LAB BATCH II": "Object Oriented Programming Lab Batch II",
    "OS": "Operating Systems",
    "OS LAB": "Operating Systems Lab",
    "OS LAB C1": "Operating Systems Lab C1",
    "OS LAB C2": "Operating Systems Lab C2",
    "OS LAB C3": "Operating Systems Lab C3",
    "OS LAB BATCH I": "Operating Systems Lab Batch I",
    "OS LAB BATCH II": "Operating Systems Lab Batch II",
    "OM": "Operations Management",
    "FRM": "Financial Risk Management",
    "DPS": "Digital Production System",
    "ERMHR": "Empirical Research Methods in HR",
    "OT": "Optimization Techniques",
    "OT TR": "Optimization Techniques TR",
    "OT LAB": "Optimization Techniques Lab",
    "POC": "Principles of Communication",
    "POC LAB": "Principles of Communication Lab",
    "P&S": "Probability and Statistics",
    "P&S TR BATCH I": "Probability and Statistics TR Batch I",
    "P&S TR BATCH II": "Probability and Statistics TR Batch II",
    "PBM": "Product and Brand Management",
    "PAF": "Project Appraisal and Finance",
    "PM": "Project Management",
    "QC": "Quantum Computing",
    "RL": "Reinforcement Learning",
    "RM": "Research Methodology",
    "RFCAD": "RF Circuit & Antenna Design",
    "RFCAD LAB": "RF Circuit & Antenna Design Lab",
    "RFCD": "RF Circuit Design",
    "RFCD LAB": "RF Circuit Design Lab",
    "SSD": "Secure System Design",
    "SNA": "Social Network Analysis",
    "S&S": "Signals and Systems",
    "S&S TR C1": "Signals and Systems TR C1",
    "S&S TR C2": "Signals and Systems TR C2",
    "S&S TR C3": "Signals and Systems TR C3",
    "SC": "Soft Computing",
    "SE": "Software Engineering",
    "SE LAB": "Software Engineering Lab",
    "SE LAB BATCH I": "Software Engineering Lab Batch I",
    "SE LAB BATCH II": "Software Engineering Lab Batch II",
    "STICDT": "Special Topics in IC Design and Technology",
    "SI": "Statistical Inference",
    "SI TR": "Statistical Inference TR",
    "SAD": "System Analysis and Design",
    "SAD LAB": "System Analysis and Design Lab",
    "SDUHDL": "System Design using HDL",
    "SDUHDL LAB": "System Design using HDL Lab",
    "TOC": "Theory of Computation",
    "TQM": "Total Quality Management",
    "WCT": "Wireless Communication Technologies",
    "WCT LAB G1": "Wireless Communication Technologies Lab G1",
    "WCT LAB G2": "Wireless Communication Technologies Lab G2",
    "WCT LAB G3": "Wireless Communication Technologies Lab G3",
    "ACP": "Advanced Competitive Programming",
    "NDO": "Network Design and Optimization",
    "PR": "Pattern Recognition",
    "OTD": "Organization Theory and Development",
    "DMAA": "Data Mining: Algorithm and Applications",
    "PBI": "Programming for Business Intelligence",
}

FACULTY = {
    "AKS": "Dr. Akanksha Sirohi",
    "AK2": "Dr. Arun Kumar",
    "AK4": "Dr. Avadh Kishor",
    "AK5": "Dr. Alok Kumar Kamal",
    "AKJ": "Dr. Ankur Jaiswal",
    "AKR": "Dr. Amandeep Kaur",
    "ANJ": "Dr. Anjali",
    "ANL": "Dr. Anshul",
    "ANS": "Dr. Anuwedita Singh",
    "AS1": "Prof. Anurag Srivastava",
    "AS2": "Dr. Anuraj Singh",
    "ASY": "Dr. Amrendra Singh Yadav",
    "AT": "Prof. Aditya Trivedi",
    "BP": "Dr. Binod Prasad",
    "CTS": "Dr. Chittaranjan Swain",
    "CTY": "Dr. Chetanya Singh (IPDF)",
    "DKD": "Dr. Deepak Kumar Dewangan",
    "DS": "Dr. Debanjan Sadhya",
    "GA": "Prof. Gaurav Agrawal",
    "GAP": "Dr. Gaurav Pandey",
    "GBC": "Dr. G. Bhanu Chander",
    "GK": "Dr. Gaurav Kaushal",
    "GP": "Prof. Gyan Prakash",
    "GS": "Dr. Gaurav Sharma",
    "IAA": "Dr. Irshad Ahmad Ansari",
    "JD": "Prof. Joydip Dhar",
    "JDN": "Dr. Jatoth Deepak Naik",
    "JS": "Dr. Jeevaraj S",
    "KK": "Dr. Kapil Kant",
    "KKP": "Prof. K.K. Pattanaik",
    "KVA": "Prof. K V Arya",
    "LKD": "Dr. Lokendra Chouhan",
    "MB": "Prof. Mahua Bhattacharya",
    "MD": "Dr. Manoj Dash",
    "MKL": "Dr. Mayank Lovanshi",
    "MP1": "Prof. Manoj Patwardhan",
    "MP2": "Prof. M. Pattanaik",
    "MSP": "Dr. Manoj Singh Parihar",
    "MS": "Dr. Mahendra Kumar Shukla",
    "NB": "Prof. Naval Bajpai",
    "NKD": "Dr. Narendra Kumar Dewangan",
    "NKJ": "Dr. Neeraj Kumar Jaiswal",
    "NSP": "Dr. Narinder Singh Punn",
    "NY": "Dr. Neelesh Yadav",
    "PB": "Dr. Prabir Barman",
    "PDM": "Dr. Purnedu Mishra",
    "PKS": "Prof. P K Singh",
    "PKS2": "Dr. Praveen Kumar Singya",
    "PR": "Dr. Pinku Ranjan",
    "PS1": "Prof. Pankaj Srivastava",
    "PS2": "Dr. Pragya Shukla",
    "PSP": "Dr. Purnendu Shekhar Pandey",
    "PST": "Dr. Poornima Singh Thakur",
    "PSW": "Dr. Pragya Swami",
    "RAM": "Dr. V Ramanjaneyulu Yannam",
    "RC": "Dr. Rakesh Chowdhury",
    "RK": "Dr. Rohit Kumar",
    "RKL": "Dr. Rahul Kala",
    "RS": "Prof. Rajendra Sahu",
    "RSC": "Dr. Roshni Chakraborty",
    "RT": "Prof. Ritu Tiwari",
    "SB": "Dr. Saumya Bhadauria",
    "SBD": "Dr. Sudhansu Bala Das",
    "SJ": "Dr. Sandesh Jain",
    "SK": "Dr. Somesh Kumar",
    "SNK": "Dr. Sunil Kumar",
    "SP": "Dr. Sanku Paul",
    "SSR": "Dr. Santosh Singh Rathore",
    "SSY": "Dr. Satyendra Singh Yadav",
    "ST": "Prof. S Tapaswi",
    "SWR": "Dr. Saswata Roy",
    "TT": "Dr. Tsering Thargay",
    "VAD": "Dr. Veena Anand",
    "VKJ": "Dr. Vinod Kumar Jain",
    "VKS": "Dr. Vivek Kumar Singh",
    "VKT": "Dr. Venkata Phanikrishna B.",
    "VP": "Dr. Vinal Patel",
    "VRK": "Dr. Vijay Rao Kumbhare",
    "VS": "Dr. Vinay Singh",
    "VSB": "Dr. Vivek Singh Baghel",
    "VSR": "Dr. Vijaypal Singh Rathor",
    "VT": "Dr. Vivek Tiwari",
    "VV": "Dr. Vishal Vyas",
    "WG": "Dr. W. Wilfred Godfrey",
    "YSP": "Dr. Yashwant Singh Patel",
}

# Tuple format: (time, subject, faculty, room) — type auto-detected (Lab/Tut/Elective/Lecture)
TIMETABLE = {
    "BCS - II": {
        "Monday": [
            ("09:00-09:55", "DE", "PSW", "LT-II-008"),
            ("10:00-10:55", "P&S", "ANS", "LT-II-008"),
            ("11:00-11:55", "DS", "CTS", "LT-II-008"),
            ("12:00-12:55", "OOPS", "DS", "LT-II-008"),
            ("14:00-15:55", "DE LAB BATCH I", "PSW", "C-213"),
            ("14:00-15:55", "OOPS LAB BATCH II", "AK4", "GEN-LAB-I"),
            ("16:00-17:55", "DS LAB BATCH II", "CTS", "GEN-LAB-I"),
            ("16:00-17:55", "HWS LAB BATCH I", "NY", "G-002"),
        ],
        "Tuesday": [
            ("09:00-09:55", "MAT TR BATCH I", "RAM", "LT-II-008"),
            ("10:00-10:55", "P&S TR BATCH I", "ANS", "LT-II-008"),
            ("11:00-11:55", "HWS", "NY", "LT-II-008"),
            ("12:00-12:55", "EES", "TT", "LT-II-008"),
            ("14:00-15:55", "DE LAB BATCH II", "PSP", "C-213"),
            ("14:00-15:55", "OOPS LAB BATCH I", "DS", "GEN-LAB-I"),
            ("16:00-17:55", "DS LAB BATCH I", "CTS", "GEN-LAB-I"),
            ("16:00-17:55", "HWS LAB BATCH II", "VP", "G-002"),
        ],
        "Wednesday": [
            ("09:00-09:55", "DE", "PSW", "LT-II-008"),
            ("10:00-10:55", "P&S", "ANS", "LT-II-008"),
            ("11:00-11:55", "DS", "CTS", "LT-II-008"),
            ("12:00-12:55", "OOPS", "DS", "LT-II-008"),
            ("14:00-15:55", "MAT LAB BATCH I", "RAM", "GEN-LAB-I"),
        ],
        "Thursday": [
            ("09:00-09:55", "MAT TR BATCH II", "RAM", "LT-II-008"),
            ("10:00-10:55", "P&S TR BATCH II", "ANS", "LT-II-008"),
            ("11:00-11:55", "HWS", "NY", "LT-II-008"),
            ("12:00-12:55", "EES", "TT", "LT-II-008"),
            ("14:00-15:55", "MAT LAB BATCH II", "RAM", "GEN-LAB-I"),
        ],
        "Friday": [
            ("09:00-09:55", "DE", "PSW", "LT-II-008"),
            ("10:00-10:55", "P&S", "ANS", "LT-II-008"),
            ("11:00-11:55", "DS", "CTS", "LT-II-008"),
            ("12:00-12:55", "OOPS", "DS", "LT-II-008"),
        ],
    },
    "IMT - II": {
        "Monday": [
            ("09:00-09:55", "DE", "PKS2", "LT-II-203"),
            ("10:00-10:55", "P&S", "SP", "LT-II-203"),
            ("11:00-11:55", "DS", "VSR", "LT-II-203"),
            ("12:00-12:55", "OOPS", "ANJ", "LT-II-203"),
            ("14:00-15:55", "HWS LAB BATCH I", "PKS2", "G-002"),
            ("14:00-15:55", "OOPS LAB BATCH II", "ANJ", "GEN-LAB-II"),
            ("16:00-17:55", "OOPS LAB BATCH I", "ANJ", "GEN-LAB-II"),
            ("16:00-17:55", "DE LAB BATCH II", "MSP", "C-213"),
        ],
        "Tuesday": [
            ("09:00-09:55", "MAT TR BATCH I", "RKL", "LT-II-203"),
            ("10:00-10:55", "P&S TR BATCH I", "SP", "LT-II-203"),
            ("11:00-11:55", "HWS", "PKS2", "LT-II-203"),
            ("12:00-12:55", "EES", "TT", "LT-II-008"),
            ("14:00-15:55", "HWS LAB BATCH II", "PR", "G-002"),
            ("14:00-15:55", "DS LAB BATCH I", "VSR", "GEN-LAB-II"),
            ("16:00-17:55", "DE LAB BATCH I", "PKS2", "C-213"),
            ("16:00-17:55", "DS LAB BATCH II", "VSR", "GEN-LAB-II"),
        ],
        "Wednesday": [
            ("10:00-10:55", "P&S", "SP", "LT-II-203"),
            ("11:00-11:55", "DS", "VSR", "LT-II-203"),
            ("12:00-12:55", "OOPS", "ANJ", "LT-II-203"),
            ("14:00-15:55", "MAT LAB BATCH I", "RKL", "GEN-LAB-II"),
            ("16:00-16:55", "DE", "PKS2", "LT-II-008"),
        ],
        "Thursday": [
            ("10:00-10:55", "P&S TR BATCH II", "SP", "LT-II-203"),
            ("11:00-11:55", "HWS", "PKS2", "LT-II-203"),
            ("12:00-12:55", "EES", "TT", "LT-II-008"),
            ("14:00-15:55", "MAT LAB BATCH II", "RKL", "GEN-LAB-II"),
            ("16:00-16:55", "MAT TR BATCH II", "RKL", "LT-II-203"),
        ],
        "Friday": [
            ("10:00-10:55", "OOPS", "ANJ", "LT-II-203"),
            ("11:00-11:55", "P&S", "SP", "LT-II-203"),
            ("12:00-12:55", "DS", "VSR", "LT-II-203"),
            ("15:00-15:55", "DE", "PKS2", "LT-II-008"),
        ],
    },
    "BEE + IMG - II": {
        "Monday": [
            ("09:00-10:55", "MAT LAB BATCH II", "VSB", "GEN-LAB-I"),
            ("11:00-11:55", "HWS", "AK5", "LT-II-005"),
            ("12:00-12:55", "EES", "TT", "LT-II-005"),
            ("15:00-15:55", "P&S TR BATCH I", "KK", "LT-II-005"),
            ("16:00-16:55", "MAT TR BATCH I", "VSB", "LT-II-005"),
        ],
        "Tuesday": [
            ("10:00-10:55", "P&S", "KK", "LT-II-005"),
            ("11:00-11:55", "DS", "ANL", "LT-II-005"),
            ("12:00-12:55", "OOPS", "ANJ", "LT-II-005"),
            ("15:00-15:55", "DE", "SK", "LT-II-005"),
        ],
        "Wednesday": [
            ("09:00-10:55", "MAT LAB BATCH I", "VSB", "GEN-LAB-I"),
            ("11:00-11:55", "HWS", "AK5", "LT-II-005"),
            ("12:00-12:55", "EES", "TT", "LT-II-005"),
            ("14:00-14:55", "MAT TR BATCH II", "VSB", "LT-II-005"),
            ("15:00-15:55", "P&S TR BATCH II", "KK", "LT-II-005"),
            ("16:00-17:55", "DE LAB BATCH I", "SK", "C-213"),
            ("16:00-17:55", "OOPS LAB BATCH II", "NKD", "GEN-LAB-I"),
        ],
        "Thursday": [
            ("10:00-10:55", "P&S", "KK", "LT-II-005"),
            ("11:00-11:55", "DS", "ANL", "LT-II-005"),
            ("12:00-12:55", "OOPS", "ANJ", "LT-II-005"),
            ("15:00-15:55", "DE", "SK", "LT-II-005"),
            ("16:00-17:55", "DS LAB BATCH II", "ANL", "GEN-LAB-I"),
            ("16:00-17:55", "HWS LAB BATCH I", "AK5", "G-002"),
        ],
        "Friday": [
            ("09:00-09:55", "DE", "SK", "LT-II-005"),
            ("10:00-10:55", "P&S", "KK", "LT-II-005"),
            ("11:00-11:55", "DS", "ANL", "LT-II-005"),
            ("12:00-12:55", "OOPS", "ANJ", "LT-II-005"),
            ("14:00-15:55", "DE LAB BATCH II", "SK", "C-213"),
            ("14:00-15:55", "OOPS LAB BATCH I", "NKD", "GEN-LAB-I"),
            ("16:00-17:55", "DS LAB BATCH I", "ANL", "GEN-LAB-I"),
            ("16:00-17:55", "HWS LAB BATCH II", "AK5", "G-002"),
        ],
    },
    "BMS + IMG - II": {
        "Monday": [
            ("09:00-10:55", "MAT LAB BATCH II", "SSY", "GEN-LAB-II"),
            ("11:00-11:55", "HWS", "GAP", "LT-II-006"),
            ("12:00-12:55", "EES", "AS1", "LT-II-006"),
            ("14:00-14:55", "MAT TR BATCH I", "SSY", "LT-II-006"),
            ("15:00-15:55", "P&S TR BATCH I", "PB", "LT-II-006"),
        ],
        "Tuesday": [
            ("09:00-09:55", "DE", "GAP", "LT-II-006"),
            ("10:00-10:55", "P&S", "PB", "LT-II-006"),
            ("11:00-11:55", "DS", "SBD", "LT-II-006"),
            ("12:00-12:55", "OOPS", "NKJ", "LT-II-006"),
        ],
        "Wednesday": [
            ("09:00-10:55", "MAT LAB BATCH I", "SSY", "GEN-LAB-II"),
            ("11:00-11:55", "HWS", "GAP", "LT-II-006"),
            ("12:00-12:55", "EES", "AS1", "LT-II-006"),
            ("14:00-14:55", "MAT TR BATCH II", "SSY", "LT-II-006"),
            ("15:00-15:55", "P&S TR BATCH II", "PB", "LT-II-006"),
            ("16:00-17:55", "HWS LAB BATCH I", "GAP", "G-002"),
            ("16:00-17:55", "OOPS LAB BATCH II", "NKJ", "GEN-LAB-II"),
        ],
        "Thursday": [
            ("09:00-09:55", "DE", "GAP", "LT-II-006"),
            ("10:00-10:55", "P&S", "PB", "LT-II-006"),
            ("11:00-11:55", "DS", "SBD", "LT-II-006"),
            ("12:00-12:55", "OOPS", "NKJ", "LT-II-006"),
            ("16:00-17:55", "OOPS LAB BATCH I", "NKJ", "GEN-LAB-II"),
            ("16:00-17:55", "DE LAB BATCH II", "JDN", "C-213"),
        ],
        "Friday": [
            ("09:00-09:55", "DE", "GAP", "LT-II-006"),
            ("10:00-10:55", "P&S", "PB", "LT-II-006"),
            ("11:00-11:55", "DS", "SBD", "LT-II-006"),
            ("12:00-12:55", "OOPS", "NKJ", "LT-II-006"),
            ("14:00-15:55", "HWS LAB BATCH II", "IAA", "G-002"),
            ("14:00-15:55", "DS LAB BATCH I", "SBD", "GEN-LAB-II"),
            ("16:00-17:55", "DE LAB BATCH I", "GAP", "C-213"),
            ("16:00-17:55", "DS LAB BATCH II", "SBD", "GEN-LAB-II"),
        ],
    },
    "BEE - IV": {
        "Monday": [
            ("10:00-10:55", "M&I", "GK", "LT-I-101"),
            ("11:00-11:55", "POC", "BP", "LT-I-101"),
            ("12:00-12:55", "AE", "NY", "LT-I-101"),
            ("14:00-14:55", "CS TR", "VP", "LT-I-101"),
            ("15:00-15:55", "SDUHDL", "SK", "LT-I-101"),
        ],
        "Tuesday": [
            ("11:00-11:55", "CS", "VP", "LT-I-101"),
            ("12:00-12:55", "E&I", "RS", "LT-I-101"),
            ("14:00-15:55", "POC LAB", "BP", "EEE DEPT"),
            ("16:00-17:55", "AE LAB", "NY", "EEE DEPT"),
        ],
        "Wednesday": [
            ("10:00-10:55", "M&I", "GK", "LT-I-101"),
            ("11:00-11:55", "POC", "BP", "LT-I-101"),
            ("12:00-12:55", "AE", "NY", "LT-I-101"),
            ("15:00-15:55", "SDUHDL", "SK", "LT-I-101"),
        ],
        "Thursday": [
            ("09:00-10:55", "SDUHDL LAB", "SK", "EEE DEPT"),
            ("11:00-11:55", "CS", "VP", "LT-I-101"),
            ("12:00-12:55", "E&I", "RS", "LT-I-101"),
            ("16:00-17:55", "M&I LAB", "SSY", "EEE DEPT"),
        ],
        "Friday": [
            ("10:00-10:55", "M&I", "GK", "LT-I-101"),
            ("11:00-11:55", "POC", "BP", "LT-I-101"),
            ("12:00-12:55", "AE", "NY", "LT-I-101"),
            ("15:00-15:55", "CS", "VP", "LT-I-101"),
            ("16:00-16:55", "SDUHDL", "SK", "LT-I-101"),
        ],
    },
    "BMS - IV": {
        "Monday": [
            ("09:00-09:55", "OS", "RK", "LT-I-102"),
            ("10:00-10:55", "SE", "RK", "LT-I-102"),
            ("11:00-11:55", "CN", "YSP", "LT-I-102"),
            ("12:00-12:55", "MDA", "PDM", "LT-I-102"),
            ("15:00-15:55", "E&I", "AKS", "LT-I-102"),
        ],
        "Tuesday": [
            ("09:00-10:55", "ANM LAB", "AS2", "LT-I-102"),
            ("11:00-11:55", "ANM", "AS2", "LT-I-102"),
            ("14:00-15:55", "OS LAB", "RK", "ES DEPT"),
            ("16:00-17:55", "SE LAB", "RK", "ES DEPT"),
        ],
        "Wednesday": [
            ("09:00-09:55", "OS", "RK", "LT-I-102"),
            ("10:00-10:55", "SE", "RK", "LT-I-102"),
            ("11:00-11:55", "CN", "YSP", "LT-I-102"),
            ("12:00-12:55", "MDA", "PDM", "LT-I-102"),
            ("15:00-15:55", "E&I", "AKS", "LT-I-102"),
        ],
        "Thursday": [
            ("11:00-11:55", "ANM", "AS2", "LT-I-102"),
            ("14:00-15:55", "CN LAB", "YSP", "ES DEPT"),
            ("16:00-17:55", "MDA LAB", "PDM", "ES DEPT"),
        ],
        "Friday": [
            ("09:00-09:55", "OS", "RK", "LT-I-102"),
            ("10:00-10:55", "SE", "RK", "LT-I-102"),
            ("11:00-11:55", "CN", "YSP", "LT-I-102"),
            ("12:00-12:55", "MDA", "PDM", "LT-I-102"),
            ("14:00-14:55", "ANM", "AS2", "LT-I-102"),
        ],
    },
    "BCS - IV": {
        "Monday": [
            ("10:00-10:55", "OS", "DKD", "LT-I-111"),
            ("11:00-11:55", "TOC", "VKJ", "LT-I-111"),
            ("12:00-12:55", "MFC", "WG", "LT-I-111"),
            ("16:00-16:55", "SE", "SSR", "LT-I-111"),
        ],
        "Tuesday": [
            ("09:00-09:55", "MFC TR BATCH I", "WG", "LT-I-111"),
            ("10:00-10:55", "E&I", "AKS", "LT-I-111"),
            ("11:00-12:55", "OS LAB BATCH I", "DKD", "GEN-LAB-I"),
            ("11:00-12:55", "CN LAB BATCH II", "NSP", "GEN-LAB-II"),
            ("15:00-15:55", "CN", "ST", "LT-I-111"),
        ],
        "Wednesday": [
            ("10:00-10:55", "OS", "DKD", "LT-I-111"),
            ("11:00-11:55", "CN", "ST", "LT-I-111"),
            ("12:00-12:55", "MFC", "WG", "LT-I-111"),
            ("15:00-15:55", "TOC", "VKJ", "LT-I-111"),
            ("16:00-16:55", "SE", "SSR", "LT-I-111"),
        ],
        "Thursday": [
            ("09:00-10:55", "CN LAB BATCH I", "NSP", "GEN-LAB-II"),
            ("09:00-10:55", "SE LAB BATCH II", "SSR", "GEN-LAB-I"),
            ("11:00-12:55", "OS LAB BATCH II", "DKD", "GEN-LAB-I"),
            ("11:00-12:55", "SE LAB BATCH I", "SSR", "GEN-LAB-II"),
            ("14:00-14:55", "MFC TR BATCH II", "WG", "LT-I-111"),
            ("15:00-15:55", "E&I", "AKS", "LT-I-111"),
        ],
        "Friday": [
            ("10:00-10:55", "OS", "DKD", "LT-I-111"),
            ("11:00-11:55", "CN", "ST", "LT-I-111"),
            ("12:00-12:55", "MFC", "WG", "LT-I-111"),
            ("15:00-15:55", "TOC", "VKJ", "LT-I-111"),
            ("16:00-16:55", "SE", "SSR", "LT-I-111"),
        ],
    },
    "IMT - IV": {
        "Monday": [
            ("10:00-10:55", "OS", "ANL/SWR", "LT-II-207"),
            ("11:00-12:55", "OS LAB C3", "SWR", "GEN-LAB-I"),
            ("11:00-12:55", "OS LAB C2", "GBC", "GEN-LAB-II"),
            ("14:00-14:55", "CN", "VKS/LKD", "LT-II-207"),
            ("15:00-15:55", "S&S", "GS", "LT-II-207"),
            ("16:00-16:55", "TOC", "SWR", "LT-II-207"),
        ],
        "Tuesday": [
            ("09:00-10:55", "CN LAB C3", "LKD", "GEN-LAB-II"),
            ("09:00-10:55", "GT LAB C2", "AKJ", "GEN-LAB-I"),
            ("11:00-11:55", "GT", "AKJ", "LT-II-207"),
            ("12:00-12:55", "E&I", "AKS", "LT-II-207"),
            ("14:00-14:55", "S&S TR C1", "GS", "LT-II-207"),
        ],
        "Wednesday": [
            ("10:00-10:55", "OS", "ANL/SWR", "LT-II-207"),
            ("11:00-12:55", "GT LAB C3", "AKJ", "GEN-LAB-I"),
            ("14:00-14:55", "CN", "VKS/LKD", "LT-II-207"),
            ("15:00-15:55", "S&S", "GS", "LT-II-207"),
            ("16:00-16:55", "TOC", "SWR", "LT-II-207"),
        ],
        "Thursday": [
            ("11:00-11:55", "GT", "AKJ", "LT-II-207"),
            ("12:00-12:55", "E&I", "AKS", "LT-II-207"),
            ("14:00-14:55", "S&S TR C3", "GS", "LT-II-207"),
        ],
        "Friday": [
            ("09:00-09:55", "TOC", "SWR", "LT-II-207"),
            ("10:00-10:55", "OS", "ANL/SWR", "LT-II-207"),
            ("11:00-12:55", "CN LAB C2", "LKD", "GEN-LAB-I"),
            ("14:00-14:55", "GT", "AKJ", "LT-II-207"),
            ("15:00-15:55", "CN", "VKS/LKD", "LT-II-207"),
            ("16:00-16:55", "S&S", "GS", "LT-II-207"),
        ],
    },
    "IMG - IV": {
        "Monday": [
            ("10:00-10:55", "OS", "ANL/SWR", "LT-II-207"),
            ("14:00-14:55", "CN", "VKS/LKD", "LT-II-207"),
            ("15:00-15:55", "S&S", "SNK", "LT-II-205"),
            ("16:00-16:55", "TOC", "SWR", "LT-II-207"),
        ],
        "Tuesday": [
            ("11:00-11:55", "GT", "AKJ", "LT-II-207"),
            ("12:00-12:55", "E&I", "AKS", "LT-II-207"),
        ],
        "Wednesday": [
            ("10:00-10:55", "OS", "ANL/SWR", "LT-II-207"),
            ("11:00-12:55", "OS LAB C1", "GBC", "GEN-LAB-II"),
            ("14:00-14:55", "CN", "VKS/LKD", "LT-II-207"),
            ("15:00-15:55", "S&S", "SNK", "LT-II-205"),
            ("16:00-16:55", "TOC", "SWR", "LT-II-207"),
        ],
        "Thursday": [
            ("09:00-10:55", "CN LAB C1", "VKS", "LT-II-207"),
            ("11:00-11:55", "GT", "AKJ", "LT-II-207"),
            ("12:00-12:55", "E&I", "AKS", "LT-II-207"),
            ("15:00-15:55", "S&S TR C2", "SNK", "LT-II-207"),
        ],
        "Friday": [
            ("09:00-09:55", "TOC", "SWR", "LT-II-207"),
            ("10:00-10:55", "OS", "ANL/SWR", "LT-II-207"),
            ("11:00-12:55", "GT LAB C1", "PST", "GEN-LAB-II"),
            ("14:00-14:55", "GT", "AKJ", "LT-II-207"),
            ("15:00-15:55", "CN", "VKS/LKD", "LT-II-207"),
            ("16:00-16:55", "S&S", "SNK", "LT-II-205"),
        ],
    },
    "BEE - VI": {
        "Monday": [
            ("09:00-09:55", "IOTA", "PSP", "LT-I-107"),
            ("10:00-10:55", "RFCD", "RC", "LT-I-107"),
            ("11:00-11:55", "MES", "VRK", "LT-I-107"),
            ("12:00-12:55", "DC", "RC", "LT-I-107"),
            ("14:00-15:55", "RFCD LAB", "RC", "EEE DEPT"),
            ("16:00-16:55", "DTR", "PSW", "LT-I-107"),
        ],
        "Tuesday": [
            ("09:00-10:55", "IOTA LAB", "PSP", "EEE DEPT"),
            ("11:00-11:55", "VLSISP", "SJ", "LT-I-107"),
            ("12:00-12:55", "AER", "MSP", "LT-I-107"),
            ("16:00-16:55", "DTR", "PSW", "LT-I-107"),
        ],
        "Wednesday": [
            ("09:00-09:55", "IOTA", "PSP", "LT-I-107"),
            ("10:00-10:55", "RFCD", "RC", "LT-I-107"),
            ("11:00-11:55", "MES", "VRK", "LT-I-107"),
            ("12:00-12:55", "DC", "RC", "LT-I-107"),
            ("14:00-15:55", "MES LAB", "VRK", "EEE DEPT"),
        ],
        "Thursday": [
            ("11:00-11:55", "VLSISP", "SJ", "LT-I-107"),
            ("12:00-12:55", "AER", "MSP", "LT-I-107"),
            ("16:00-16:55", "DTR", "PSW", "LT-I-107"),
        ],
        "Friday": [
            ("09:00-09:55", "IOTA", "PSP", "LT-I-107"),
            ("10:00-10:55", "RFCD", "RC", "LT-I-107"),
            ("11:00-11:55", "MES", "VRK", "LT-I-107"),
            ("12:00-12:55", "DC", "RC", "LT-I-107"),
            ("14:00-14:55", "VLSISP", "SJ", "LT-I-107"),
        ],
    },
    "BMS - VI": {
        "Monday": [
            ("09:00-09:55", "QC", "SP/PS1", "LT-I-207"),
            ("10:00-10:55", "OT", "JS", "LT-I-207"),
            ("11:00-11:55", "SI", "KK", "LT-I-207"),
            ("12:00-12:55", "AIML", "SBD", "LT-I-207"),
        ],
        "Tuesday": [
            ("10:00-10:55", "AER", "NKJ/PS1", "LT-I-207"),
            ("11:00-11:55", "CCT", "YSP", "LT-I-208"),
        ],
        "Wednesday": [
            ("09:00-09:55", "QC", "SP/PS1", "LT-I-207"),
            ("10:00-10:55", "OT", "JS", "LT-I-207"),
            ("11:00-11:55", "SI", "KK", "LT-I-207"),
            ("12:00-12:55", "AIML", "SBD", "LT-I-207"),
            ("14:00-14:55", "SI TR", "KK", "LT-I-207"),
            ("15:00-15:55", "CCT", "YSP", "LT-I-208"),
        ],
        "Thursday": [
            ("10:00-10:55", "AER", "NKJ/PS1", "LT-I-207"),
            ("11:00-11:55", "OT TR", "JS", "LT-I-207"),
        ],
        "Friday": [
            ("09:00-09:55", "QC", "SP/PS1", "LT-I-207"),
            ("10:00-10:55", "OT", "JS", "LT-I-207"),
            ("11:00-11:55", "SI", "KK", "LT-I-207"),
            ("12:00-12:55", "AIML", "SBD", "LT-I-207"),
            ("15:00-15:55", "CCT", "YSP", "LT-I-208"),
            ("16:00-16:55", "AER", "NKJ/PS1", "LT-I-207"),
        ],
    },
    "BCS - VI": {
        "Monday": [
            ("09:00-09:55", "NIC", "NSP", "LT-II-105"),
            ("10:00-10:55", "ML", "VT", "LT-II-105"),
            ("11:00-11:55", "ISS", "SB", "LT-II-105"),
            ("12:00-12:55", "ACP", "AK4", "LT-II-105"),
            ("14:00-15:55", "ML LAB BATCH I", "ASY", "CSE DEPT"),
            ("16:00-16:55", "GT", "PKS", "LT-II-105"),
        ],
        "Tuesday": [
            ("10:00-10:55", "HCI", "DKD", "LT-II-105"),
            ("11:00-11:55", "AER", "KVA", "LT-II-105"),
            ("14:00-15:55", "ISS LAB BATCH II", "SB", "CSE DEPT"),
            ("16:00-16:55", "GT", "PKS", "LT-II-105"),
        ],
        "Wednesday": [
            ("09:00-09:55", "NIC", "NSP", "LT-II-105"),
            ("10:00-10:55", "ML", "VT", "LT-II-105"),
            ("11:00-11:55", "ISS", "SB", "LT-II-105"),
            ("12:00-12:55", "ACP", "AK4", "LT-II-105"),
            ("14:00-15:55", "ISS LAB BATCH I", "SB", "CSE DEPT"),
            ("16:00-17:55", "ML LAB BATCH II", "ASY", "CSE DEPT"),
        ],
        "Thursday": [
            ("12:00-12:55", "AER", "KVA", "LT-II-105"),
            ("15:00-15:55", "HCI", "DKD", "LT-II-105"),
            ("16:00-16:55", "GT", "PKS", "LT-II-105"),
        ],
        "Friday": [
            ("09:00-09:55", "NIC", "NSP", "LT-II-105"),
            ("10:00-10:55", "ML", "VT", "LT-II-105"),
            ("11:00-11:55", "ISS", "SB", "LT-II-105"),
            ("12:00-12:55", "ACP", "AK4", "LT-II-105"),
            ("14:00-14:55", "HCI", "DKD", "LT-II-105"),
        ],
    },
    "IMT - VI": {
        "Monday": [
            ("10:00-10:55", "HCI", "VKT", "LT-II-108"),
            ("11:00-11:55", "WCT", "MS", "LT-II-108"),
            ("12:00-12:55", "ML", "AT", "LT-II-108"),
            ("14:00-14:55", "GAT", "VSB", "LT-II-108"),
            ("16:00-16:55", "IIOTC", "VKS", "LT-II-108"),
        ],
        "Tuesday": [
            ("11:00-11:55", "PR", "MB", "LT-II-108"),
            ("12:00-12:55", "AER", "VAD", "LT-II-108"),
            ("14:00-15:55", "ML LAB G2", "AT", "IT DEPT"),
            ("16:00-16:55", "IIOTC", "VKS", "LT-II-108"),
        ],
        "Wednesday": [
            ("10:00-10:55", "HCI", "VKT", "LT-II-108"),
            ("11:00-11:55", "WCT", "MS", "LT-II-108"),
            ("12:00-12:55", "ML", "AT", "LT-II-108"),
            ("14:00-15:55", "WCT LAB G2", "MS", "IT DEPT"),
            ("16:00-16:55", "GAT", "VSB", "LT-II-108"),
        ],
        "Thursday": [
            ("11:00-11:55", "PR", "MB", "LT-II-108"),
            ("12:00-12:55", "AER", "VAD", "LT-II-108"),
            ("14:00-15:55", "ML LAB G3", "AT/VKT", "IT DEPT"),
            ("16:00-16:55", "IIOTC", "VKS", "LT-II-108"),
        ],
        "Friday": [
            ("09:00-09:55", "GAT", "VSB", "LT-II-108"),
            ("10:00-10:55", "HCI", "VKT", "LT-II-108"),
            ("11:00-11:55", "WCT", "MS", "LT-II-108"),
            ("12:00-12:55", "ML", "AT", "LT-II-108"),
            ("14:00-14:55", "PR", "MB", "LT-II-108"),
            ("15:00-16:55", "WCT LAB G3", "MS", "IT DEPT"),
        ],
    },
    "IMG - VI": {
        "Monday": [
            ("10:00-10:55", "HCI", "VKT", "LT-II-108"),
            ("11:00-11:55", "WCT", "MS", "LT-II-108"),
            ("12:00-12:55", "ML", "AT", "LT-II-108"),
            ("14:00-14:55", "GAT", "VSB", "LT-II-108"),
            ("16:00-16:55", "IIOTC", "VKS", "LT-II-108"),
        ],
        "Tuesday": [
            ("11:00-11:55", "PR", "MB", "LT-II-108"),
            ("12:00-12:55", "AER", "VAD", "LT-II-108"),
            ("14:00-15:55", "ML LAB G1", "AT/VKT", "IT DEPT"),
            ("16:00-16:55", "IIOTC", "VKS", "LT-II-108"),
        ],
        "Wednesday": [
            ("10:00-10:55", "HCI", "VKT", "LT-II-108"),
            ("11:00-11:55", "WCT", "MS", "LT-II-108"),
            ("12:00-12:55", "ML", "AT", "LT-II-108"),
            ("14:00-15:55", "WCT LAB G1", "RT", "IT DEPT"),
            ("16:00-16:55", "GAT", "VSB", "LT-II-108"),
        ],
        "Thursday": [
            ("11:00-11:55", "PR", "MB", "LT-II-108"),
            ("12:00-12:55", "AER", "VAD", "LT-II-108"),
            ("16:00-16:55", "IIOTC", "VKS", "LT-II-108"),
        ],
        "Friday": [
            ("09:00-09:55", "GAT", "VSB", "LT-II-108"),
            ("10:00-10:55", "HCI", "VKT", "LT-II-108"),
            ("11:00-11:55", "WCT", "MS", "LT-II-108"),
            ("12:00-12:55", "ML", "AT", "LT-II-108"),
            ("14:00-14:55", "PR", "MB", "LT-II-108"),
        ],
    },
    "BEE - VIII": {
        "Monday": [
            ("10:00-10:55", "SAS", "PR", "LT-I-202"),
            ("11:00-11:55", "ASP", "SJ", "LT-I-202"),
        ],
        "Wednesday": [
            ("10:00-10:55", "SAS", "PR", "LT-I-202"),
            ("11:00-11:55", "ASP", "SJ", "LT-I-202"),
        ],
        "Friday": [
            ("10:00-10:55", "SAS", "PR", "LT-I-202"),
            ("11:00-11:55", "ASP", "SJ", "LT-I-202"),
        ],
    },
    "BMS - VIII": {
        "Tuesday": [("11:00-11:55", "CCT", "YSP", "LT-I-208")],
        "Wednesday": [("15:00-15:55", "CCT", "YSP", "LT-I-208")],
        "Friday": [("15:00-15:55", "CCT", "YSP", "LT-I-208")],
    },
    "BCS - VIII": {
        "Monday": [
            ("10:00-10:55", "OT", "NSP", "LT-II-106"),
            ("11:00-11:55", "NDO", "ASY", "LT-II-106"),
        ],
        "Wednesday": [
            ("10:00-10:55", "OT", "NSP", "LT-II-106"),
            ("11:00-11:55", "NDO", "ASY", "LT-II-106"),
        ],
        "Friday": [
            ("10:00-10:55", "OT", "NSP", "LT-II-106"),
            ("11:00-11:55", "NDO", "ASY", "LT-II-106"),
        ],
    },
    "IMT - VIII": {
        "Monday": [
            ("10:00-10:55", "IOTA", "GBC", "LT-II-204"),
            ("11:00-11:55", "DM", "RSC", "LT-II-204"),
            ("12:00-12:55", "NIC", "RT", "LT-II-106"),
            ("14:00-14:55", "MCOM", "VKT", "LT-II-204"),
            ("15:00-15:55", "DL", "RKL", "LT-II-204"),
        ],
        "Tuesday": [
            ("11:00-11:55", "BT", "NKD", "LT-II-204"),
            ("12:00-12:55", "SSD", "VSR", "LT-II-204"),
            ("16:00-17:55", "DM LAB BATCH I", "RSC", "IT DEPT"),
        ],
        "Wednesday": [
            ("10:00-10:55", "IOTA", "GBC", "LT-II-204"),
            ("11:00-11:55", "DM", "RSC", "LT-II-204"),
            ("12:00-12:55", "NIC", "RT", "LT-II-106"),
            ("15:00-15:55", "MCOM", "VKT", "LT-II-204"),
            ("16:00-16:55", "DL", "RKL", "LT-II-204"),
        ],
        "Thursday": [
            ("11:00-11:55", "BT", "NKD", "LT-II-204"),
            ("12:00-12:55", "SSD", "VSR", "LT-II-204"),
            ("16:00-17:55", "DM LAB BATCH II", "RSC", "IT DEPT"),
        ],
        "Friday": [
            ("10:00-10:55", "DM", "RSC", "LT-II-204"),
            ("11:00-11:55", "IOTA", "GBC", "LT-II-204"),
            ("12:00-12:55", "BT", "NKD", "LT-II-204"),
            ("14:00-14:55", "NIC", "RT", "LT-II-106"),
            ("15:00-15:55", "MCOM", "VKT", "LT-II-204"),
            ("16:00-16:55", "SSD", "VSR", "LT-II-204"),
            ("17:00-17:55", "DL", "RKL", "LT-II-204"),
        ],
    },
    "IMG - VIII": {
        "Monday": [
            ("10:00-10:55", "MM", "AK2", "LT-I-011"),
            ("11:00-11:55", "BRM", "NB", "LT-I-011"),
            ("12:00-12:55", "FEM", "GA", "LT-I-011"),
            ("14:00-14:55", "OM", "GP", "LT-I-011"),
            ("15:00-15:55", "IF/CM/ASPM/MR/SAPM/OTD/DMAA", "RS/MP1/MD/VV/TT/MKL", "LT-I-101, 102, 201"),
            ("16:00-16:55", "MR/FRM/DPS/ERMHR/PBI", "MD/VV/VS/TT/MKL", "LT-I-101, 102, 201"),
        ],
        "Tuesday": [
            ("11:00-11:55", "CCS", "MKL", "LT-I-011"),
            ("16:00-17:55", "CCS Lab", "MKL", "G-002"),
        ],
        "Wednesday": [
            ("10:00-10:55", "MM", "AK2", "LT-I-011"),
            ("11:00-11:55", "BRM", "NB", "LT-I-011"),
            ("12:00-12:55", "FEM", "GA", "LT-I-011"),
            ("14:00-14:55", "OM", "GP", "LT-I-011"),
            ("15:00-15:55", "IF/CM/ASPM/MR/SAPM/OTD/DMAA", "RS/MP1/MD/VV/TT/MKL", "LT-I-101, 102, 201"),
            ("16:00-16:55", "MR/FRM/DPS/ERMHR/PBI", "MD/VV/VS/TT/MKL", "LT-I-101, 102, 201"),
        ],
        "Thursday": [
            ("11:00-11:55", "CCS", "MKL", "LT-I-011"),
        ],
        "Friday": [
            ("10:00-10:55", "MM", "AK2", "LT-I-011"),
            ("11:00-11:55", "BRM", "NB", "LT-I-011"),
            ("12:00-12:55", "FEM", "GA", "LT-I-011"),
            ("14:00-14:55", "OM", "GP", "LT-I-011"),
            ("15:00-15:55", "IF/CM/ASPM/MR/SAPM/OTD/DMAA", "RS/MP1/MD/VV/TT/MKL", "LT-I-101, 102, 201"),
            ("16:00-16:55", "MR/FRM/DPS/ERMHR/PBI", "MD/VV/VS/TT/MKL", "LT-I-101, 102, 201"),
        ],
    },
    "IMT - X": {
        "Monday": [
            ("15:00-15:55", "DL", "PST", "LT-II-203"),
            ("16:00-16:55", "DIS", "KKP", "LT-II-203"),
        ],
        "Wednesday": [
            ("15:00-15:55", "DL", "PST", "LT-II-203"),
            ("16:00-16:55", "DIS", "KKP", "LT-II-203"),
        ],
        "Friday": [
            ("15:00-15:55", "DL", "PST", "LT-II-203"),
            ("16:00-16:55", "DIS", "KKP", "LT-II-203"),
        ],
    },
    "B.TECH IT (LE)": {
        "Monday": [("12:00-12:55", "NIC", "RT", "LT-II-106")],
        "Tuesday": [("12:00-12:55", "SSD", "VSR", "LT-II-204")],
        "Wednesday": [("12:00-12:55", "NIC", "RT", "LT-II-106")],
        "Thursday": [("12:00-12:55", "SSD", "VSR", "LT-II-204")],
        "Friday": [
            ("14:00-14:55", "NIC", "RT", "LT-II-106"),
            ("16:00-16:55", "SSD", "VSR", "LT-II-204"),
        ],
    },
}

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

ROMAN_TO_NUM = {
    "I": "1", "II": "2", "III": "3", "IV": "4", "V": "5",
    "VI": "6", "VII": "7", "VIII": "8", "IX": "9", "X": "10",
}
NUM_TO_ROMAN = {v: k for k, v in ROMAN_TO_NUM.items()}

COMMON_SHORT_WORDS = {
    "is", "or", "it", "in", "at", "to", "me", "my", "by", "on", "of",
    "go", "do", "no", "up", "hi", "as", "an", "am", "be", "if", "so",
    "we", "us", "he", "ok", "se", "ka", "ki", "ke", "ko", "ya", "aur",
    "and", "for", "all", "sir", "mam", "lab", "tut", "kal", "aaj", "kab",
    "hai", "kya", "bf", "tt", "dl",
}
STRICT_UPPER_WORDS = COMMON_SHORT_WORDS - {"dl"}
# Faculty codes that overlap with major subject codes (require prof/sir context)
FACULTY_REQUIRE_CTX = {"ds"}

IGNORE_FOR_FACULTY_FUZZY = {
    "aaj", "kal", "parso", "today", "tomorrow", "yesterday", "abhi", "next",
    "monday", "mon", "tuesday", "tue", "wednesday", "wed", "thursday", "thu",
    "friday", "fri", "saturday", "sat", "sunday", "sun", "somwar", "mangalwar",
    "budhwar", "guruwar", "shukrawar", "shaniwar", "ravivar", "itwar",
    "mess", "menu", "khana", "food", "meal", "lunch", "dinner", "breakfast",
    "nashta", "snacks", "snack", "shaam", "subah", "raat", "dopahar", "chai",
    "paneer", "chole", "bhature", "dal", "dosa", "idli", "poha", "roti",
    "class", "classes", "timetable", "schedule", "lecture", "tutorial", "room",
    "khali", "busy", "free", "chutti", "timing", "timings", "time", "baje",
    "kaha", "kahan", "kiski", "kisko", "kiska", "padhate", "padhati", "batao",
    "dikhao", "mera", "meri", "nahi", "raha", "rahi", "bhai", "help", "hello",
    "sweet", "meetha", "egg", "anda", "south", "indian", "library", "lrc",
}

PROF_TITLES = {"dr", "prof", "professor", "mr", "ms", "mrs", "sir", "madam", "mam", "faculty", "maam"}
SUBJECTS_UPPER = {k.upper(): v for k, v in SUBJECTS.items()}


def _compact(text):
    return re.sub(r"[^a-z0-9]", "", str(text or "").lower())


def _normalize_batch_str(text):
    s = str(text or "").upper().replace("B.TECH", "BTECH")
    s = re.sub(r"[^A-Z0-9\s]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def _expand_rooms(room_str):
    """Expands 'LT-I-101, 102, 201' into ['LT-I-101', 'LT-I-102', 'LT-I-201']."""
    raw = str(room_str or "").strip()
    if not raw:
        return []
    parts = [p.strip() for p in raw.split(",") if p.strip()]
    if len(parts) == 1:
        return parts
    prefix_m = re.match(r"^(.*-)(\d+[A-Za-z]?)$", parts[0])
    prefix = prefix_m.group(1) if prefix_m else ""
    out = [parts[0]]
    for p in parts[1:]:
        if prefix and re.fullmatch(r"\d+[A-Za-z]?", p):
            out.append(prefix + p)
        else:
            out.append(p)
    return out


def _infer_type(subj):
    su = subj.upper()
    if "LAB" in su:
        return "Lab"
    if re.search(r"\bTR\b", su):
        return "Tut"
    if "/" in su:
        return "Elective"
    return "Lecture"


def _subject_matches(slot_subj, target_code):
    su = slot_subj.strip().upper()
    tu = target_code.strip().upper()
    if su == tu or su.startswith(tu + " "):
        return True
    if "/" in su and tu in [p.strip() for p in su.split("/")]:
        return True
    return False


def parse_time_range(time_str):
    s = str(time_str or "").strip().upper()
    if not s:
        return None, None
    matches = re.findall(r"(\d{1,2})(?::(\d{2}))?\s*(AM|PM)?", s)
    if len(matches) < 2:
        return None, None

    def to_mins(h_str, m_str, ampm):
        h = int(h_str)
        m = int(m_str) if m_str else 0
        if ampm == "PM" and h < 12:
            h += 12
        elif ampm == "AM" and h == 12:
            h = 0
        elif not ampm and 1 <= h <= 7:
            h += 12
        return h * 60 + m

    start = to_mins(*matches[0])
    end = to_mins(*matches[1])
    if end <= start and end < 12 * 60:
        end += 12 * 60
    return start, end


def _parse_slot_item(slot, time_hint=""):
    if isinstance(slot, dict):
        subj = str(slot.get("subject") or slot.get("course") or slot.get("code") or "").strip()
        typ = str(slot.get("type") or _infer_type(subj)).strip()
        return {
            "time": str(slot.get("time") or slot.get("slot") or time_hint).strip(),
            "subject": subj,
            "faculty": str(slot.get("faculty") or slot.get("prof") or slot.get("teacher") or "").strip(),
            "room": str(slot.get("room") or slot.get("venue") or "").strip(),
            "type": typ,
        }
    if isinstance(slot, (list, tuple)):
        parts = [str(x).strip() for x in slot] + [""] * 5
        if time_hint:
            subj = parts[0]
            return {"time": time_hint, "subject": subj, "faculty": parts[1], "room": parts[2], "type": parts[3] or _infer_type(subj)}
        subj = parts[1]
        return {"time": parts[0], "subject": subj, "faculty": parts[2], "room": parts[3], "type": parts[4] or _infer_type(subj)}
    text = str(slot or "").strip()
    m = re.match(r"^(\d{1,2}(?::\d{2})?\s*(?:AM|PM)?\s*[-–to]+\s*\d{1,2}(?::\d{2})?\s*(?:AM|PM)?)\s+(.+)$", text, re.I)
    if m and not time_hint:
        subj = m.group(2).strip()
        return {"time": m.group(1).strip(), "subject": subj, "faculty": "", "room": "", "type": _infer_type(subj)}
    return {"time": time_hint, "subject": text, "faculty": "", "room": "", "type": _infer_type(text)}


# ---- Build fast lookup indexes once on import ----
_INDEXED_TT = {}
_ROOMS = {}
_ROOM_NUMS = {}
_FAC_TOKENS = {}
_BATCH_KEYS = []

for _batch, _day_map in TIMETABLE.items():
    if not isinstance(_day_map, dict):
        continue
    _BATCH_KEYS.append((_normalize_batch_str(_batch), _batch))
    _INDEXED_TT[_batch] = {}

    for _day_k, _raw_slots in _day_map.items():
        _dp = _day_k.strip().lower()[:3]
        _slot_list = []
        if isinstance(_raw_slots, dict):
            for _tk, _sv in _raw_slots.items():
                if _sv:
                    _slot_list.append(_parse_slot_item(_sv, time_hint=str(_tk)))
        elif isinstance(_raw_slots, (list, tuple)):
            for _s in _raw_slots:
                if _s:
                    _slot_list.append(_parse_slot_item(_s))
        elif _raw_slots:
            _slot_list.append(_parse_slot_item(_raw_slots))

        for _sl in _slot_list:
            _st, _en = parse_time_range(_sl["time"])
            _sl["start_m"] = _st
            _sl["end_m"] = _en
            _sl["fac_codes"] = [fp.strip().upper() for fp in _sl["faculty"].split("/") if fp.strip()]
            _expanded = _expand_rooms(_sl["room"])
            _sl["room_codes"] = {_compact(r) for r in _expanded if r}
            for _rm in _expanded:
                _ROOMS.setdefault(_compact(_rm), _rm)
                _num_m = re.search(r"(\d{3,4}[a-z]?)$", _rm.strip(), re.I)
                if _num_m:
                    _ROOM_NUMS.setdefault(_num_m.group(1).lower(), set()).add(_rm)

        _slot_list.sort(key=lambda x: x["start_m"] if x["start_m"] is not None else 9999)
        _INDEXED_TT[_batch][_dp] = _slot_list

# Add friendly alias for B.TECH IT (LE)
_BATCH_KEYS.append(("IT LE", "B.TECH IT (LE)"))
_BATCH_KEYS.sort(key=lambda x: len(x[0]), reverse=True)

for _fcode, _fname in FACULTY.items():
    _FAC_TOKENS[_fcode] = {w for w in re.findall(r"[a-z]+", str(_fname).lower()) if len(w) >= 3 and w not in PROF_TITLES}

_all_fac_words = {}
for _fcode, _ws in _FAC_TOKENS.items():
    for _w in _ws:
        _all_fac_words.setdefault(_w, set()).add(_fcode)
_FAC_VOCAB = {w: next(iter(codes)) for w, codes in _all_fac_words.items() if len(codes) == 1}
_FAC_WORD_LIST = sorted(_FAC_VOCAB.keys())


def get_sample_batches(limit=4):
    return list(TIMETABLE.keys())[:limit]


def get_batch_day_slots(batch, day_name):
    return _INDEXED_TT.get(batch, {}).get(day_name.strip().lower()[:3], [])


def _format_faculty_display(fac_raw):
    if not fac_raw:
        return ""
    codes = [c.strip() for c in fac_raw.split("/") if c.strip()]
    if len(codes) == 1:
        c = codes[0]
        return f"{FACULTY[c]} ({c})" if c in FACULTY else c
    if len(codes) <= 2:
        return " / ".join(f"{FACULTY[c]} ({c})" if c in FACULTY else c for c in codes)
    return fac_raw


def _format_slot(sl):
    subj = sl["subject"]
    subj_full = SUBJECTS.get(subj) or SUBJECTS_UPPER.get(subj.upper(), "")
    subj_txt = f"{subj} ({subj_full})" if subj_full and subj_full.lower() != subj.lower() else subj
    if sl["type"] and sl["type"] != "Lecture" and sl["type"].upper() not in subj.upper():
        subj_txt += f" [{sl['type']}]"

    parts = [p for p in [sl["time"], subj_txt] if p]
    line = "• " + " — ".join(parts)

    extras = []
    if sl["faculty"]:
        extras.append(_format_faculty_display(sl["faculty"]))
    if sl["room"]:
        extras.append(f"Room: {sl['room']}")
    if extras:
        line += "\n  " + " | ".join(extras)
    return line


def detect_batch(text):
    t_norm = _normalize_batch_str(text)
    if not t_norm:
        return None
    tokens = t_norm.split()
    converted = [NUM_TO_ROMAN.get(tok, tok) for tok in tokens]

    extra = []
    for m in re.finditer(r"\b([A-Z]{2,5})(\d{1,2})\b", t_norm):
        extra.append(f"{m.group(1)} {NUM_TO_ROMAN.get(m.group(2), m.group(2))}")
    for m in re.finditer(r"\b([A-Z]{2,5})(VIII|VII|III|IV|VI|II|IX|X|V|I)\b", t_norm):
        extra.append(f"{m.group(1)} {m.group(2)}")

    space = re.sub(r"\s+", " ", " " + " ".join(converted) + " " + " ".join(extra) + " ")
    for b_norm, orig in _BATCH_KEYS:
        if re.search(rf"(?<![A-Z0-9]){re.escape(b_norm)}(?![A-Z0-9])", space):
            return orig
    return None


def detect_faculty(text):
    t_str = str(text or "")
    low = t_str.lower()
    prof_ctx = bool(re.search(r"\b(prof|professor|dr|faculty|sir|madam|mam|maam|teach|padha|padhate|padhati)\b", low))
    acad_ctx = prof_ctx or bool(re.search(r"\b(class|batch|lecture)\b", low))

    # 1. Exact faculty code
    for code in FACULTY.keys():
        cl = code.lower()
        if cl in FACULTY_REQUIRE_CTX:
            if re.search(rf"\b{re.escape(cl)}\b", low) and prof_ctx:
                return code
        elif cl in STRICT_UPPER_WORDS:
            if re.search(rf"\b{re.escape(code.upper())}\b", t_str) and acad_ctx:
                return code
        elif re.search(rf"\b{re.escape(cl)}\b", low):
            return code

    # 2. Exact name token match
    words = [w for w in re.findall(r"[a-z]+", low) if len(w) >= 3 and w not in PROF_TITLES and w not in IGNORE_FOR_FACULTY_FUZZY]
    if not words:
        return None

    best_code, best_hits = None, 0
    for code, fwords in _FAC_TOKENS.items():
        hits = sum(1 for w in words if w in fwords)
        if hits > best_hits:
            best_code, best_hits = code, hits
    if best_hits >= 1:
        return best_code

    # 3. Careful fuzzy match (min len 4 so 'kal'/'sun'/'mon' never hit 'kala')
    if acad_ctx or len(words) <= 3:
        for w in words:
            if len(w) >= 4:
                close = difflib.get_close_matches(w, _FAC_WORD_LIST, n=1, cutoff=0.82)
                if close:
                    return _FAC_VOCAB[close[0]]
    return None


def detect_room(text):
    t_str = str(text or "")
    t_comp = _compact(t_str)
    if len(t_comp) < 3:
        return None

    for rc in sorted(_ROOMS.keys(), key=len, reverse=True):
        if len(rc) >= 4 and rc in t_comp:
            return _ROOMS[rc]

    if len(t_comp) >= 5 and any(k in t_str.lower() for k in ("lab", "lt", "aud", "sem", "room", "hall")):
        cleaned = re.sub(r"\b(abhi|khali|free|busy|hai|kya|me|ka|ki|ke|aaj|kal|today|tomorrow|room)\b", "", t_str.lower())
        cc = _compact(cleaned)
        if len(cc) >= 5:
            prefix_hits = [disp for rc, disp in _ROOMS.items() if rc.startswith(cc)]
            if len(prefix_hits) == 1:
                return prefix_hits[0]

    low = t_str.lower()
    for num in re.findall(r"\b(\d{3,4}[a-z]?)\b", low):
        if num in _ROOM_NUMS:
            matches = sorted(_ROOM_NUMS[num])
            if len(matches) == 1 or re.search(r"\b(room|lt|lab|khali|free|class|venue)\b", low):
                return matches[0]
    return None


def detect_subject(text):
    t_str = str(text or "")
    low = t_str.lower()
    acad_ctx = bool(re.search(r"\b(class|subject|course|full form|kab|kaha|kiski|kisko|prof|faculty|syllabus|slot|lecture|lab|tut)\b", low))

    for code in sorted(SUBJECTS.keys(), key=len, reverse=True):
        cl = code.lower()
        if cl in STRICT_UPPER_WORDS:
            if re.search(rf"\b{re.escape(code.upper())}\b", t_str) and (acad_ctx or t_str.strip().upper() == code.upper()):
                return code
        elif len(code) >= 2 and re.search(rf"(?<![a-z0-9]){re.escape(cl)}(?![a-z0-9])", low):
            return code

    for code, full in sorted(SUBJECTS.items(), key=lambda x: len(x[1]), reverse=True):
        if len(full) >= 6 and full.lower() in low:
            return code
    return None


def format_batch_day(batch, day_name, compact=False):
    slots = get_batch_day_slots(batch, day_name)
    if not slots:
        return f"📅 *{batch} — {day_name}:*\nKoi class nahi hai (chutti / timetable me entry nahi hai)."
    lines = [f"📅 *{batch} — {day_name}*"]
    for sl in slots:
        if compact:
            r = f" ({sl['room']})" if sl["room"] else ""
            lines.append(f"• {sl['time']} — {sl['subject']}{r}")
        else:
            lines.append(_format_slot(sl))
    return "\n".join(lines)


def format_current_or_next_class(batch, now_dt):
    mins = now_dt.hour * 60 + now_dt.minute
    day_idx = now_dt.weekday()
    today = DAYS[day_idx]
    slots = [s for s in get_batch_day_slots(batch, today) if s["start_m"] is not None]

    if not slots:
        tmr = DAYS[(day_idx + 1) % 7]
        tmr_slots = get_batch_day_slots(batch, tmr)
        if tmr_slots:
            return f"📅 *{batch} — {today}:* Koi class nahi hai 🎉\n\n*Kal ({tmr}) pehli class:*\n{_format_slot(tmr_slots[0])}"
        return f"📅 *{batch} — {today}:* Koi class nahi hai 🎉"

    for i, s in enumerate(slots):
        end_m = s["end_m"] or (s["start_m"] + 60)
        if s["start_m"] <= mins <= end_m:
            msg = f"🟢 *Abhi chal rahi hai ({batch}):*\n{_format_slot(s)}"
            if i + 1 < len(slots):
                msg += f"\n\n⏭️ *Uske baad:*\n{_format_slot(slots[i + 1])}"
            return msg
        if mins < s["start_m"]:
            hrs, rem = divmod(s["start_m"] - mins, 60)
            wait = f"{hrs}h {rem}m me" if hrs else f"{rem} min me"
            return f"⏭️ *Next class ({batch} — {wait}):*\n{_format_slot(s)}"

    tmr = DAYS[(day_idx + 1) % 7]
    tmr_slots = get_batch_day_slots(batch, tmr)
    msg = f"✅ *{batch}:* Aaj ki saari classes khatam! 🎉"
    if tmr_slots:
        msg += f"\n\n*Kal ({tmr}) pehli class:*\n{_format_slot(tmr_slots[0])}"
    return msg


def format_faculty(fac_code, day_filter=None):
    fac_name = FACULTY.get(fac_code, fac_code)
    f_up = fac_code.upper()
    found = {}
    for batch, day_map in _INDEXED_TT.items():
        for dp, slots in day_map.items():
            if day_filter and dp != day_filter.lower()[:3]:
                continue
            day_full = next((d for d in DAYS if d.lower()[:3] == dp), dp.title())
            for sl in slots:
                if f_up in sl["fac_codes"]:
                    key = (batch, sl["subject"] or "N/A")
                    r_txt = f" ({sl['room']})" if sl["room"] else ""
                    found.setdefault(key, []).append(f"{day_full[:3]} {sl['time']}{r_txt}")

    title = f"👨‍🏫 *{fac_name} ({fac_code})*" + (f" — {day_filter}" if day_filter else "")
    if not found:
        return f"{title}\nTimetable me koi class entry nahi mili."
    lines = [title]
    for (batch, subj), entries in found.items():
        sf = SUBJECTS.get(subj) or SUBJECTS_UPPER.get(subj.upper(), "")
        s_lbl = f"{subj} ({sf})" if sf else subj
        lines.append(f"• *{batch}* — {s_lbl}\n  " + ", ".join(entries))
    return "\n".join(lines)


def format_subject(subj_code, batch_filter=None):
    full = SUBJECTS.get(subj_code) or SUBJECTS_UPPER.get(subj_code.upper(), subj_code)
    found = []
    for batch, day_map in _INDEXED_TT.items():
        if batch_filter and batch != batch_filter:
            continue
        for dp, slots in day_map.items():
            day_full = next((d for d in DAYS if d.lower()[:3] == dp), dp.title())
            for sl in slots:
                if _subject_matches(sl["subject"], subj_code):
                    r = f" | {sl['room']}" if sl["room"] else ""
                    f = f" | {sl['faculty']}" if sl["faculty"] else ""
                    s_lbl = f" [{sl['subject']}]" if sl["subject"].upper() != subj_code.upper() else ""
                    found.append(f"• *{batch}* — {day_full[:3]} {sl['time']}{s_lbl}{r}{f}")

    title = f"📚 *{subj_code} — {full}*" + (f" ({batch_filter})" if batch_filter else "")
    if not found:
        return f"{title}\nTimetable me koi slot nahi mila."
    lines = [title] + found[:15]
    if len(found) > 15:
        lines.append(f"...aur {len(found) - 15} aur slots.")
    return "\n".join(lines)


def format_room(room_name, day_filter=None, check_now_dt=None):
    rc = _compact(room_name)
    if check_now_dt is not None:
        dp_now = DAYS[check_now_dt.weekday()].lower()[:3]
        mins = check_now_dt.hour * 60 + check_now_dt.minute
        busy = []
        for batch, day_map in _INDEXED_TT.items():
            for sl in day_map.get(dp_now, []):
                if rc in sl["room_codes"] and sl["start_m"] is not None:
                    if sl["start_m"] <= mins <= (sl["end_m"] or sl["start_m"] + 60):
                        busy.append(f"{batch} — {sl['subject']} ({sl['time']})")
        if busy:
            return f"🔴 *{room_name} abhi busy hai:*\n" + "\n".join(busy)
        return f"🟢 *{room_name} abhi khali lag raha hai* (timetable ke hisaab se)."

    lines = []
    for batch, day_map in _INDEXED_TT.items():
        for dp, slots in day_map.items():
            if day_filter and dp != day_filter.lower()[:3]:
                continue
            day_full = next((d for d in DAYS if d.lower()[:3] == dp), dp.title())
            for sl in slots:
                if rc in sl["room_codes"]:
                    fac = f" ({sl['faculty']})" if sl["faculty"] else ""
                    lines.append(f"• *{day_full[:3]}* {sl['time']} — {batch} | {sl['subject']}{fac}")

    title = f"🏫 *Room {room_name}" + (f" ({day_filter})" if day_filter else "") + ":*"
    if not lines:
        return f"{title}\nKoi class entry nahi mili."
    return title + "\n" + "\n".join(lines)
