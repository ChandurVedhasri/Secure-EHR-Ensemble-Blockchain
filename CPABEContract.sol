pragma solidity >= 0.8.11 <= 0.8.11;
pragma experimental ABIEncoderV2;
//cheque solidity code
contract CPABEContract {

    uint public patientCount = 0; 
    mapping(uint => patient) public patientList; 
     struct patient
     {
       string user;
       string heartcondition;
       string desc;
       string attributes;
       string prescription;
       string consult_date; 
       string status;
     }
 
   // events 
   event patientCreated(uint indexed _patientId);

  
   //function  to save EHR details
   function createEHR(string memory usr, string memory condition, string memory descs, string memory attribute, string memory pres, string memory dd, string memory st) public {
      patientList[patientCount] = patient(usr, condition, descs, attribute, pres, dd, st);
      emit patientCreated(patientCount);
      patientCount++;
    }

     function updateStatus(uint i) public { 
      patientList[i].status = "Confirmed";
   }

     //get patient count
    function getPatientCount()  public view returns (uint) {
          return  patientCount;
    }

    function getStatus(uint i) public view returns (string memory) {
        patient memory p = patientList[i];
	return p.status;
    }

    function getOwner(uint i) public view returns (string memory) {
        patient memory p = patientList[i];
	return p.user;
    }

    function getCondition(uint i) public view returns (string memory) {
        patient memory p = patientList[i];
	return p.heartcondition;
    }

    function getDescription(uint i) public view returns (string memory) {
        patient memory p = patientList[i];
	return p.desc;
    }

    function getAttributes(uint i) public view returns (string memory) {
        patient memory p = patientList[i];
	return p.attributes;
    }

    function getPrescription(uint i) public view returns (string memory) {
       patient memory p = patientList[i];
	return p.prescription;
    }

    function getDate(uint i) public view returns (string memory) {
        patient memory p = patientList[i];
	return p.consult_date;
    }

    uint public userCount = 0; 
    mapping(uint => user) public usersList; 
     struct user
     {
       string username;
       string email;
       string password;
       string phone;
       string home_address;       
       string selfdesc;
       string usertype;
     }
 
   // events
 
   event userCreated(uint indexed _userId);
 
  function createUser(string memory _username, string memory _email, string memory _password, string memory _phone, string memory _address, string memory sd, string memory ut) public {
      usersList[userCount] = user(_username, _email, _password, _phone, _address, sd, ut);
      emit userCreated(userCount);
      userCount++;
    }

     function getSelfDescription(uint i) public view returns (string memory) {
        user memory usr = usersList[i];
	return usr.selfdesc;
    }

     //get user count
    function getUserCount()  public view returns (uint) {
          return  userCount;
    }

    function getUsername(uint i) public view returns (string memory) {
        user memory usr = usersList[i];
	return usr.username;
    }

    function getPassword(uint i) public view returns (string memory) {
        user memory usr = usersList[i];
	return usr.password;
    }

    function getEmail(uint i) public view returns (string memory) {
        user memory usr = usersList[i];
	return usr.email;
    }

    function getPhone(uint i) public view returns (string memory) {
        user memory usr = usersList[i];
	return usr.phone;
    }

    function getAddress(uint i) public view returns (string memory) {
        user memory usr = usersList[i];
	return usr.home_address;
    }

    function getUserType(uint i) public view returns (string memory) {
        user memory usr = usersList[i];
	return usr.usertype;
    }
}