import pandas as pd
import json
from chunk import process_text
from ai_analysis import get_llama_response, get_llama_response2


def get_sttm1(text):
    try:
        chunks = process_text(text, env_path=".env", overlap_ratio=0.1)
    except Exception as e:
        print(f"[ERROR] Failed in process_text(): {e}")
        return []

    all_responses = []
    for chunk in chunks:
        try:
            response = get_llama_response(chunk)
            all_responses.append(response)
        except Exception as e:
            print(f"[ERROR] Failed to get response for a chunk: {e}")
            all_responses.append("{}")  # push empty JSON instead of failing

    return all_responses



def get_sttm_all(text):
    try:
        all_response = get_sttm1(text)

        raw_json = "\n".join(all_response)

        # LLM final refinement
        try:
            response = get_llama_response2(raw_json)
            print ("response from llama*************************************************************************************************************************\n", response)
        except Exception as e:
            print(f"[ERROR] get_llama_response2() failed: {e}")
            return pd.DataFrame()  # safely return empty df

        # JSON parsing
        try:
            data = json.loads(response)
        except Exception as e:
            print(f"[ERROR] JSON parsing failed: {e}")
            print("Raw JSON received from model:\n", response)
            return pd.DataFrame()

        df = pd.DataFrame(data)
        print(df)
        return df

    except Exception as e:
        print(f"[FATAL ERROR] in get_sttm(): {e}")
        return pd.DataFrame()



# plsql_code = """

#   CREATE OR REPLACE PROCEDURE DE_CARDS_CRIT.MAB_EDC_LEADS_STG2 
#     AS 
#     BEGIN
#     DECLARE
#     FIYEAR NUMBER(4);
#     CNT Number;
#     MAX_LEADDATE VARCHAR(9);
#     BEGIN
#     /* CHANGE BACK TO 3 BELOW*/
#       If (Extract (Month From Sysdate)<=3) Then FIYEAR := (Extract (Year From Sysdate)-1);
#       else FIYEAR := EXTRACT (year FROM sysdate);
#       End If;
#       BEGIN
#         EXECUTE IMMEDIATE 'DROP TABLE MAB_MID_LG_ACCT_TEMP';
#         EXCEPTION WHEN OTHERS THEN NULL;
#       END;
#     -- MAB_CA_ACCT_DETAIL_1 USED FROM CA_LEADS_PENETRATION  
#       Execute Immediate 'Create table MAB_MID_LG_ACCT_TEMP tablespace TAB_TBLSPC_DE_MAB as
#       Select Distinct M.MID,M.BARCODE,M.LG_CODE,M.SE_CODE,B.PAYMENT_ACCT_NUMBER,Foracid, Foracid ACCT_NUM, ACID,ACTIVTN_DATE  from 
#       DE_CARDS_CRIT.MAB_MID_LG_MST M 
#       LEFT JOIN MAB_EDC_PAY_ACCT_NUMBR_TMP B on M.MID = B.MID1
#       LEFT JOIN MAB_CA_ACCT_DETAIL_1 C on Trim(B.PAYMENT_ACCT_NUMBER) = Trim(C.Foracid)
#       WHERE Trim(Barcode) is not null ';
#       EXECUTE IMMEDIATE 'alter table MAB_MID_LG_ACCT_TEMP noparallel';
#       Dbms_Stats.Gather_Table_Stats('DE_CARDS_CRIT','MAB_MID_LG_ACCT_TEMP',Degree =>4);
#       BEGIN
#         Execute Immediate 'DROP TABLE MAB_MIN_MID_EDC_TEMP';
#         EXCEPTION WHEN OTHERS THEN NULL;
#       END;
      
#       Execute Immediate 'Create table MAB_MIN_MID_EDC_TEMP tablespace TAB_TBLSPC_DE_MAB as
#       Select Min(MID) MID, BARCODE,PAYMENT_ACCT_NUMBER,Foracid,Foracid ACCT_NUM, ACID,ACTIVTN_DATE 
#       From MAB_MID_LG_ACCT_TEMP 
#       Group By Barcode,Payment_Acct_Number,Foracid, Acid,Activtn_Date ';
#       EXECUTE IMMEDIATE 'alter table MAB_MIN_MID_EDC_TEMP noparallel';
#       Dbms_Stats.Gather_Table_Stats('DE_CARDS_CRIT','MAB_MIN_MID_EDC_TEMP',Degree =>4);
#       BEGIN
#         EXECUTE IMMEDIATE 'DROP TABLE MAB_EDC_LEAD_WORKING_PAN_TEMP';
#         EXCEPTION WHEN OTHERS THEN NULL;
#       END;
#     -- MAB_CA_ACCT_DETAIL_1 USED FROM CA_LEADS_PENETRATION  
#       EXECUTE IMMEDIATE 'CREATE TABLE MAB_EDC_LEAD_WORKING_PAN_TEMP TABLESPACE TAB_TBLSPC_DE_MAB AS 
#       Select A.LEADID, A.CUSTOMERID, A.LEADCREATEDDATE, A.CUSTOMERNAME, A.LEADSOURCE, A.PRODUCT, A.SUBPRODUCT, 
#       A.LEADSTATUS, A.LEADBRANCHCODE, A.CRMNEXTLG_EMPID, A.LASTMODIFIEDON, A.ADDRESS2, A.MOBILEPHONE,
#       A.LGSMROLENAME, A.LG_CHANNEL, A.LGROLENAME, A.LG_NAME, A.PAN_NO, A.BARCODENO, A.REJECT_REASON,
#       B.Foracid ACCT_NUM, B.ACID,B.ACTIVTN_DATE,C.MID,C.DOI 
#       FROM CRM_LIVE_NEXT_LEADS_EDC A 
#       INNER JOIN (Select Foracid, ACID,ACTIVTN_DATE,PAN_NO FROM mab_ca_acct_detail_1 
#       where Trim(PAN_NO) not in(''FORM60'',''NOTAPPLCBL'') )B ON  A.PAN_NO = B.PAN_NO
#       LEFT JOIN MAB_EDC_MIN_MID_NUM_TEMP C on (B.Foracid) = (C.PAYMENT_ACCT_NUMBER)
#       WHERE A.LeadID not in (Select LeadID from MAB_EDC_LEAD_WORKING_CUST_TEMP)';
      
#       EXECUTE IMMEDIATE 'alter table MAB_EDC_LEAD_WORKING_PAN_TEMP noparallel';
#       Dbms_Stats.Gather_Table_Stats('DE_CARDS_CRIT','MAB_EDC_LEAD_WORKING_PAN_TEMP',Degree =>4);
#       BEGIN
#         EXECUTE IMMEDIATE 'DROP TABLE MAB_EDC_LEAD_BARCODE_TEMP';
#         EXCEPTION WHEN OTHERS THEN NULL;
#       END;
      
#       EXECUTE IMMEDIATE 'CREATE TABLE MAB_EDC_LEAD_BARCODE_TEMP TABLESPACE TAB_TBLSPC_DE_MAB AS 
#       Select A.LEADID, A.CUSTOMERID, A.LEADCREATEDDATE, A.CUSTOMERNAME, A.LEADSOURCE, A.PRODUCT, A.SUBPRODUCT, 
#       A.LEADSTATUS, A.LEADBRANCHCODE, A.CRMNEXTLG_EMPID, A.LASTMODIFIEDON, A.ADDRESS2, A.MOBILEPHONE,
#       A.LGSMROLENAME, A.LG_CHANNEL, A.LGROLENAME, A.LG_NAME, A.PAN_NO, A.BARCODENO, A.REJECT_REASON,
#       B.Foracid ,B.ACCT_NUM, B.ACID,B.ACTIVTN_DATE,C.MID,C.DOI 
#       FROM CRM_LIVE_NEXT_LEADS_EDC A 
#       INNER JOIN MAB_MIN_MID_EDC_TEMP B on Trim(A.BARCODENO) = Trim(B.BARCODE)
#       LEFT JOIN MAB_EDC_MIN_MID_NUM_TEMP C on (B.Foracid) = (C.PAYMENT_ACCT_NUMBER)
#       WHERE A.LeadID not in (Select LeadID from MAB_EDC_LEAD_WORKING_CUST_TEMP)
#       and A.LeadID not in (Select LeadID from MAB_EDC_LEAD_WORKING_PAN_TEMP)';
#       EXECUTE IMMEDIATE 'alter table MAB_EDC_LEAD_BARCODE_TEMP noparallel';
#       Dbms_Stats.Gather_Table_Stats('DE_CARDS_CRIT','MAB_EDC_LEAD_BARCODE_TEMP',Degree =>4);
#       BEGIN
#         EXECUTE IMMEDIATE 'DROP TABLE MAB_EDC_LEAD_WORKING_FN_TEMP';
#         EXCEPTION WHEN OTHERS THEN NULL;
#       END;
      
#       EXECUTE IMMEDIATE 'CREATE TABLE MAB_EDC_LEAD_WORKING_FN_TEMP TABLESPACE TAB_TBLSPC_DE_MAB AS 
#       Select LEADID,CUSTOMERID ,LEADCREATEDDATE,CUSTOMERNAME,LEADSOURCE,PRODUCT,SUBPRODUCT,
#       LEADSTATUS,LEADBRANCHCODE,CRMNEXTLG_EMPID,LASTMODIFIEDON,ADDRESS2,MOBILEPHONE,LGSMROLENAME,
#       LG_CHANNEL,LGROLENAME,LG_NAME,PAN_NO,BARCODENO,REJECT_REASON,Foracid,ACCT_NUM,
#       ACID,ACTIVTN_DATE,MID,DOI 
#       FROM MAB_EDC_LEAD_WORKING_CUST_TEMP A
      
#       UNION ALL
#       Select LEADID,CUSTOMERID ,LEADCREATEDDATE,CUSTOMERNAME,LEADSOURCE,PRODUCT,SUBPRODUCT,
#       LEADSTATUS,LEADBRANCHCODE,CRMNEXTLG_EMPID,LASTMODIFIEDON,ADDRESS2,MOBILEPHONE,LGSMROLENAME,
#       LG_CHANNEL,LGROLENAME,LG_NAME,PAN_NO,BARCODENO,REJECT_REASON,ACCT_NUM Foracid,ACCT_NUM,
#       ACID,ACTIVTN_DATE,MID,DOI 
#       FROM MAB_EDC_LEAD_WORKING_PAN_TEMP
      
#       UNION All
      
#       Select LEADID,CUSTOMERID ,LEADCREATEDDATE,CUSTOMERNAME,LEADSOURCE,PRODUCT,SUBPRODUCT,
#       LEADSTATUS,LEADBRANCHCODE,CRMNEXTLG_EMPID,LASTMODIFIEDON,ADDRESS2,MOBILEPHONE,LGSMROLENAME,
#       LG_CHANNEL,LGROLENAME,LG_NAME,PAN_NO,BARCODENO,REJECT_REASON,Foracid,ACCT_NUM,
#       ACID,ACTIVTN_DATE,MID,DOI 
#       FROM MAB_EDC_LEAD_BARCODE_TEMP 
      
#       UNION All
      
#       Select LEADID,CUSTOMERID ,LEADCREATEDDATE,CUSTOMERNAME,LEADSOURCE,PRODUCT,SUBPRODUCT,
#       LEADSTATUS,LEADBRANCHCODE,CRMNEXTLG_EMPID,LASTMODIFIEDON,ADDRESS2,MOBILEPHONE,LGSMROLENAME,
#       LG_CHANNEL,LGROLENAME,LG_NAME,PAN_NO,BARCODENO,REJECT_REASON,
#       ''NA'' Foracid, ''NA'' ACCT_NUM, ''NA'' ACID,sysdate ACTIVTN_DATE, '''' AS MID , to_char('''',''DD-MM-YYYY'') DOI 
#       FROM CRM_LIVE_NEXT_LEADS_EDC A
#       WHERE
#       A.Leadid not in (Select LeadID from MAB_EDC_LEAD_WORKING_CUST_TEMP)
#       and A.Leadid not in (Select LeadID from MAB_EDC_LEAD_WORKING_PAN_TEMP)
#       and A.Leadid not in (Select LeadID from MAB_EDC_LEAD_BARCODE_TEMP )';
#       EXECUTE IMMEDIATE 'alter table MAB_EDC_LEAD_WORKING_FN_TEMP noparallel';
#       Dbms_Stats.Gather_Table_Stats('DE_CARDS_CRIT','MAB_EDC_LEAD_WORKING_FN_TEMP',Degree =>4);
#     -- FINAL TABLE 1, DO NOT DROP OR TRUNCATE, INSERT DATA
#     -- IF TABLE DOES NOT EXIST , THEN CREATE TABLE
#     -- ELSE INSERT INTO MAB_EDC_LEAD_FINAL AS SELECT  
#       SELECT COUNT(*) INTO CNT FROM USER_TABLES WHERE TABLE_NAME = 'MAB_EDC_LEAD_FINAL';
      
#       If CNT > 0 Then
#     -- SELECTING MAX LEADCREATE DATE FROM FINAL TABLE
#       EXECUTE IMMEDIATE 'Select Max(Trunc(Leadcreateddate)) From Mab_Edc_Lead_Final' Into Max_Leaddate;
      
#     -- DELETING FOR MAX LEADCREATE DATE AS THERE WILL BE DUPE, COZ INSERTING DATA >= MAX LEADCREATEDATE FROM FINAL TABLE
#       Execute Immediate 'DELETE FROM MAB_EDC_LEAD_FINAL 
#       WHERE TRUNC(LEADCREATEDDATE) = TO_DATE('''||MAX_LEADDATE||''',''DD-MON-YY'') ';
#       Commit;
      
#       EXECUTE IMMEDIATE 'INSERT INTO MAB_EDC_LEAD_FINAL
#       Select A.LEADID, A.CUSTOMERID, A.LEADCREATEDDATE, A.CUSTOMERNAME, A.LEADSOURCE, A.PRODUCT, A.SUBPRODUCT, 
#       A.LEADSTATUS, A.LEADBRANCHCODE, A.CRMNEXTLG_EMPID, A.LASTMODIFIEDON, A.ADDRESS2, A.MOBILEPHONE,
#       A.LGSMROLENAME, A.LG_CHANNEL, A.LGROLENAME, A.LG_NAME, A.PAN_NO, A.BARCODENO, A.REJECT_REASON,
#       A.Foracid ,A.ACCT_NUM, A.ACID,A.ACTIVTN_DATE,A.MID,A.DOI ,
#       CASE WHEN TRIM(A.Foracid) = Trim(B.PAYMENT_ACCT_NUMBER) Then 1 ELSE 0 END FLG_MID_INSTALLED,
#       Case 
#         When Upper(Trim(LEADSTATUS)) = Upper(''Follow Up'') then ''Follow Up''
#         When Upper(Trim(LEADSTATUS)) = Upper(''Interaction Rejected'') then ''NI / Rejected''
#         When Upper(Trim(LEADSTATUS)) = Upper(''Manual Assignment'') then ''Unactioned''
#         When Upper(Trim(LEADSTATUS)) = Upper(''Documents Submitted'') then ''Doc. Submitted''
#         When Upper(Trim(LEADSTATUS)) = Upper(''Auto Assignment'') then ''Unactioned''
#         When Upper(Trim(LEADSTATUS)) = Upper(''Not Contactable'') then ''Not Contactable''
#         When Upper(Trim(LEADSTATUS)) = Upper(''Not Interested'') then ''NI / Rejected''
#         When Upper(Trim(LEADSTATUS)) = Upper(''Sales Closed'') then ''Sales Closed''
#         When Upper(Trim(LEADSTATUS)) = Upper(''Rejected'') then ''Rejected''
#         When Upper(Trim(LEADSTATUS)) = Upper(''Lead Deferred'') then ''Follow Up'' else ''NA'' 
#       END Final_STATUS,
#       Case 
#         when ACTIVTN_DATE < TO_DATE(CONCAT(''01-APR-'','''||FIYEAR||'''),''DD-MON-YY'') and nvl(Trim(ACCT_NUM),''NA'') <> ''NA'' then ''ETB'' 
#         when ACTIVTN_DATE >= TO_DATE(CONCAT(''01-APR-'','''||FIYEAR||'''),''DD-MON-YY'') and nvl(Trim(ACCT_NUM),''NA'') <> ''NA'' then ''NTB'' 
#         else ''NA'' 
#       END FLAG_ACCT_ETB_NTB,
#       length(PAN_NO) as LEN_PAN_NO, SYSDATE AS ETL_INSERT_DATE
#       From MAB_EDC_LEAD_WORKING_FN_TEMP A 
#       Left Join 
#       (Select Distinct Payment_Acct_Number From Mab_Edc_Pay_Acct_Numbr_Tmp) B 
#       ON TRIM(A.ACCT_NUM) = Trim(B.PAYMENT_ACCT_NUMBER)';
#       COMMIT;
      
#       Else
#       BEGIN
#         BEGIN
#         EXECUTE IMMEDIATE 'DROP TABLE MAB_EDC_LEAD_FINAL';
#         EXCEPTION WHEN OTHERS THEN NULL;
#         End;
#       EXECUTE IMMEDIATE 'CREATE TABLE MAB_EDC_LEAD_FINAL TABLESPACE TAB_TBLSPC_DE_MAB AS 
#       Select A.LEADID, A.CUSTOMERID, A.LEADCREATEDDATE, A.CUSTOMERNAME, A.LEADSOURCE, A.PRODUCT, A.SUBPRODUCT, 
#       A.LEADSTATUS, A.LEADBRANCHCODE, A.CRMNEXTLG_EMPID, A.LASTMODIFIEDON, A.ADDRESS2, A.MOBILEPHONE,
#       A.LGSMROLENAME, A.LG_CHANNEL, A.LGROLENAME, A.LG_NAME, A.PAN_NO, A.BARCODENO, A.REJECT_REASON,
#       A.Foracid ,A.ACCT_NUM, A.ACID,A.ACTIVTN_DATE,A.MID,A.DOI ,
#       CASE WHEN TRIM(A.Foracid) = Trim(B.PAYMENT_ACCT_NUMBER) Then 1 ELSE 0 END FLG_MID_INSTALLED,
#       Case 
#         When Upper(Trim(LEADSTATUS)) = Upper(''Follow Up'') then ''Follow Up''
#         When Upper(Trim(LEADSTATUS)) = Upper(''Interaction Rejected'') then ''NI / Rejected''
#         When Upper(Trim(LEADSTATUS)) = Upper(''Manual Assignment'') then ''Unactioned''
#         When Upper(Trim(LEADSTATUS)) = Upper(''Documents Submitted'') then ''Doc. Submitted''
#         When Upper(Trim(LEADSTATUS)) = Upper(''Auto Assignment'') then ''Unactioned''
#         When Upper(Trim(LEADSTATUS)) = Upper(''Not Contactable'') then ''Not Contactable''
#         When Upper(Trim(LEADSTATUS)) = Upper(''Not Interested'') then ''NI / Rejected''
#         When Upper(Trim(LEADSTATUS)) = Upper(''Sales Closed'') then ''Sales Closed''
#         When Upper(Trim(LEADSTATUS)) = Upper(''Rejected'') then ''Rejected''
#         When Upper(Trim(LEADSTATUS)) = Upper(''Lead Deferred'') then ''Follow Up'' else ''NA'' 
#       END Final_STATUS,
#       Case 
#         when ACTIVTN_DATE < TO_DATE(CONCAT(''01-APR-'','''||FIYEAR||'''),''DD-MON-YY'') and nvl(Trim(ACCT_NUM),''NA'') <> ''NA'' then ''ETB'' 
#         when ACTIVTN_DATE >= TO_DATE(CONCAT(''01-APR-'','''||FIYEAR||'''),''DD-MON-YY'') and nvl(Trim(ACCT_NUM),''NA'') <> ''NA'' then ''NTB'' else ''NA'' 
#       END FLAG_ACCT_ETB_NTB,
#       length(PAN_NO) as LEN_PAN_NO, SYSDATE AS ETL_INSERT_DATE
#       From MAB_EDC_LEAD_WORKING_FN_TEMP A 
#       Left Join 
#       (Select Distinct Payment_Acct_Number From Mab_Edc_Pay_Acct_Numbr_Tmp) B 
#       ON TRIM(A.ACCT_NUM) = Trim(B.PAYMENT_ACCT_NUMBER)';
#       EXECUTE IMMEDIATE 'alter table MAB_EDC_LEAD_FINAL noparallel';
#       Dbms_Stats.Gather_Table_Stats('DE_CARDS_CRIT','MAB_EDC_LEAD_FINAL',Degree =>4);
#       END;
#       END IF;
      
      
#       -- DELETEING LAST FI YEAR DATA, WHEN DATE IS 1ST APRIL
#       If(Substr(SYSDATE,1,7) = '15-APR-') Then
#       Execute Immediate 'DELETE FROM Mab_Edc_Lead_Final 
#       WHERE TRUNC(LEADCREATEDDATE) < TO_DATE(''01-APR-''||EXTRACT(YEAR FROM ADD_MONTHS(SYSDATE,-3)),''DD-MON-YY'') ';
#       Commit;
#       END IF;
#     -- TARGET TABLE 2
#       BEGIN
#         EXECUTE IMMEDIATE 'DROP TABLE EDC_LEAD';
#         EXCEPTION WHEN OTHERS THEN NULL;
#       END;
#       EXECUTE IMMEDIATE 'CREATE TABLE EDC_LEAD TABLESPACE TAB_TBLSPC_DE_MAB AS
#       SELECT LEADID, CUSTOMERID, LEADCREATEDDATE, CUSTOMERNAME, LEADSOURCE, PRODUCT, SUBPRODUCT, LEADSTATUS, LEADBRANCHCODE,
#       CRMNEXTLG_EMPID, LASTMODIFIEDON, ADDRESS2, MOBILEPHONE, LGSMROLENAME, LG_CHANNEL, LGROLENAME, LG_NAME, PAN_NO, BARCODENO, REJECT_REASON,
#       ACID, ACTIVTN_DATE, MID, DOI, FLG_MID_INSTALLED, FINAL_STATUS, FLAG_ACCT_ETB_NTB, LEN_PAN_NO,SYSDATE ETL_INSERT_DATE FROM MAB_EDC_LEAD_FINAL
#       WHERE LG_CHANNEL <> ''Central Upload'' and LEADCREATEDDATE >= trunc(sysdate-90) and  LEADCREATEDDATE <= trunc(sysdate-1)';
#       EXECUTE IMMEDIATE 'alter table EDC_LEAD noparallel';
#       Dbms_Stats.Gather_Table_Stats('DE_CARDS_CRIT','EDC_LEAD',Degree =>4);
#     -- TRUNCATING TARGET TABLES FROM MAPPING
#       BEGIN
#         EXECUTE IMMEDIATE 'TRUNCATE TABLE MAB_EDC_MIN_MID_NUM_TEMP';
#         EXCEPTION WHEN OTHERS THEN NULL;
#       End;
      
#       BEGIN
#         EXECUTE IMMEDIATE 'TRUNCATE TABLE MAB_EDC_LEAD_WORKING_CUST_TEMP';
#         EXCEPTION WHEN OTHERS THEN NULL;
#       End;
      
#       BEGIN
#         EXECUTE IMMEDIATE 'TRUNCATE TABLE MAB_EDC_PAY_ACCT_NUMBR_TMP';
#         EXCEPTION WHEN OTHERS THEN NULL;
#       End;
#       Commit;
      
#       BEGIN
#         EXECUTE IMMEDIATE  'drop table MAB_CC_ACCNT_EDC';
#         EXCEPTION WHEN OTHERS THEN NULL;
#       END;
      
#     -- DROPPING TABLES CREATED IN PROC
#       BEGIN
#         EXECUTE IMMEDIATE 'DROP TABLE MAB_MID_LG_ACCT_TEMP';
#         EXCEPTION WHEN OTHERS THEN NULL;
#       End;
#         BEGIN
#         Execute Immediate 'DROP TABLE MAB_MIN_MID_EDC_TEMP';
#         EXCEPTION WHEN OTHERS THEN NULL;
#       End;
#       BEGIN
#         EXECUTE IMMEDIATE 'DROP TABLE MAB_EDC_LEAD_WORKING_PAN_TEMP';
#         EXCEPTION WHEN OTHERS THEN NULL;
#       End;
#       BEGIN
#         EXECUTE IMMEDIATE 'DROP TABLE MAB_EDC_LEAD_BARCODE_TEMP';
#         EXCEPTION WHEN OTHERS THEN NULL;
#       End;
#       BEGIN
#         EXECUTE IMMEDIATE 'DROP TABLE MAB_EDC_LEAD_WORKING_FN_TEMP';
#         EXCEPTION WHEN OTHERS THEN NULL;
#       End;
#       BEGIN
#         EXECUTE IMMEDIATE 'DROP TABLE CRM_LIVE_NEXT_LEADS_EDC';
#         EXCEPTION WHEN OTHERS THEN NULL;
#       End;
#     End;

# """


def get_sttm(plsql_code, max_attempts=6):
    df = pd.DataFrame()

    for attempt in range(1, max_attempts + 1):
        print(f"\n[INFO] Attempt {attempt} to get STTM...")

        try:
            df = get_sttm_all(plsql_code)
        except Exception as e:
            print(f"[ERROR] Exception in get_sttm on attempt {attempt}: {e}")
            df = pd.DataFrame()

        if not df.empty:
            print(f"[SUCCESS] DataFrame received on attempt {attempt}")
            return df
        else:
            print(f"[WARNING] Empty DataFrame returned on attempt {attempt}")

    print("[ERROR] All attempts failed. Returning empty DataFrame.")
    return df